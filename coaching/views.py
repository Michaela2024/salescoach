from django.shortcuts import render
import json
import google.generativeai as genai
from django.shortcuts import render, redirect, get_object_or_404
from django.conf import settings
from .models import SalesSession, Scenario, Response, Score
from .prompts import SCENARIO_PROMPT, JUDGE_PROMPT, COACHING_TIP_PROMPT
import google.generativeai as genai


# Temperature constants - defined here so they are easy to adjust
SCENARIO_TEMPERATURE = 0.9
JUDGE_TEMPERATURE = 0.0
COACHING_TEMPERATURE = 0.7

# Configure the Gemini API key
genai.configure(api_key=settings.GEMINI_API_KEY)


def home(request):
    """
    Displays the home page with scenario type choices.
    No database queries needed - just renders the template.
    """
    return render(request, 'coaching/home.html')


def start_session(request):
    """
    Creates a new session and generates a scenario.
    Only accepts POST requests - the form on the home page sends here.
    """
    if request.method == 'POST':
        scenario_type = request.POST.get('scenario_type')

        # Step 1 - Create a new session in the database
        session = SalesSession.objects.create(
            scenario_type=scenario_type
        )

        # Step 2 - Build the scenario generator prompt
        prompt = SCENARIO_PROMPT.replace('{scenario_type}', scenario_type)

        # Step 3 - Call Gemini to generate the scenario
        model = genai.GenerativeModel('gemini-2.0-flash')
        gemini_response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=SCENARIO_TEMPERATURE
            )
        )
        scenario_text = gemini_response.text.strip()

        # Step 4 - Save the scenario to the database
        scenario = Scenario.objects.create(
            session=session,
            text=scenario_text
        )

        # Step 5 - Redirect to the session page
        return redirect('session', scenario_id=scenario.id)

    # If someone visits this URL directly without a form submission
    # send them back to the home page
    return redirect('home')


def session(request, scenario_id):
    """
    Displays the scenario and the response form.
    The salesperson reads the scenario and types or speaks their response.
    """
    scenario = get_object_or_404(Scenario, id=scenario_id)

    # Work out what attempt number this will be
    # Count existing responses and add 1
    attempt_number = scenario.responses.count() + 1

    return render(request, 'coaching/session.html', {
        'scenario': scenario,
        'attempt_number': attempt_number,
    })


def submit_response(request, scenario_id):
    """
    Receives the salesperson's response.
    Calls the judge, saves the score, redirects to scorecard.
    """
    if request.method == 'POST':
        scenario = get_object_or_404(Scenario, id=scenario_id)
        response_text = request.POST.get('response_text')

        # Step 1 - Work out attempt number
        attempt_number = scenario.responses.count() + 1

        # Step 2 - Save the response
        response = Response.objects.create(
            scenario=scenario,
            text=response_text,
            attempt_number=attempt_number
        )

        # Step 3 - Build the judge prompt
        judge_prompt = JUDGE_PROMPT.replace('{scenario}', scenario.text).replace('{response}', response_text)
        

        # Step 4 - Call the judge
        model = genai.GenerativeModel('gemini-2.0-flash')
        judge_response = model.generate_content(
            judge_prompt,
            generation_config=genai.GenerationConfig(
                temperature=JUDGE_TEMPERATURE
            )
        )

        # Step 5 - Parse the JSON response
        # Step 5 - Parse the JSON response
        raw_json = judge_response.text.strip()

        # Print raw response to terminal so we can see what Gemini returned
        print("=== GEMINI RAW RESPONSE ===")
        print(raw_json)
        print("=== END RESPONSE ===")

        # Strip markdown code fences if present
        if '```' in raw_json:
            lines = raw_json.split('\n')
            lines = [l for l in lines if not l.strip().startswith('```')]
            raw_json = '\n'.join(lines)

        # Find the JSON object
        start = raw_json.find('{')
        end = raw_json.rfind('}')
        if start != -1 and end != -1:
            raw_json = raw_json[start:end+1]

        try:
            scores = json.loads(raw_json)
        except json.JSONDecodeError as e:
            print("=== JSON PARSE ERROR ===")
            print(f"Error: {e}")
            print(f"Problem area: {raw_json[max(0, e.pos-50):e.pos+50]}")
            print("=== END ERROR ===")
            raise

        # Step 6 - Work out the weakest dimension for coaching tip
        dimensions = {
            'Acknowledgement': (
                scores['acknowledgement']['score'],
                scores['acknowledgement']['feedback']
            ),
            'Tone and Politeness': (
                scores['tone']['score'],
                scores['tone']['feedback']
            ),
            'Clarity': (
                scores['clarity']['score'],
                scores['clarity']['feedback']
            ),
            'Solution Orientation': (
                scores['solution_orientation']['score'],
                scores['solution_orientation']['feedback']
            ),
        }
        weakest_dimension = min(dimensions, key=lambda d: dimensions[d][0])
        weakest_score = dimensions[weakest_dimension][0]
        weakest_feedback = dimensions[weakest_dimension][1]

        # Step 7 - Generate coaching tip
        coaching_prompt = COACHING_TIP_PROMPT.replace('{total_score}', str(scores['total_score'])).replace('{weakest_dimension}', weakest_dimension).replace('{weakest_score}', str(weakest_score)).replace('{weakest_feedback}', weakest_feedback)
        
        coaching_response = model.generate_content(
            coaching_prompt,
            generation_config=genai.GenerationConfig(
                temperature=COACHING_TEMPERATURE
            )
        )
        coaching_tip = coaching_response.text.strip()

        # Step 8 - Save the score to the database
        Score.objects.create(
            response=response,
            acknowledgement_score=scores['acknowledgement']['score'],
            acknowledgement_feedback=scores['acknowledgement']['feedback'],
            tone_score=scores['tone']['score'],
            tone_feedback=scores['tone']['feedback'],
            clarity_score=scores['clarity']['score'],
            clarity_feedback=scores['clarity']['feedback'],
            solution_score=scores['solution_orientation']['score'],
            solution_feedback=scores['solution_orientation']['feedback'],
            pressure_result=scores['pressure_language']['result'],
            pressure_feedback=scores['pressure_language']['feedback'],
            blame_result=scores['blame_or_dismissal']['result'],
            blame_feedback=scores['blame_or_dismissal']['feedback'],
            promises_result=scores['false_promises']['result'],
            promises_feedback=scores['false_promises']['feedback'],
            overall_summary=scores['overall_summary'],
            total_score=scores['total_score']
        )

        # Step 9 - Redirect to scorecard
        return redirect('scorecard', response_id=response.id)

    return redirect('home')


def scorecard(request, response_id):
    """
    Displays the full scorecard for a response.
    Retrieves the response, its scenario, and its score.
    """
    response = get_object_or_404(Response, id=response_id)
    scenario = response.scenario
    score = response.score

    # Check if any pass/fail checks failed
    any_fails = (
        score.pressure_result == 'FAIL' or
        score.blame_result == 'FAIL' or
        score.promises_result == 'FAIL'
    )

    return render(request, 'coaching/scorecard.html', {
        'response': response,
        'scenario': scenario,
        'score': score,
        'any_fails': any_fails,
    })


def retry(request, scenario_id):
    """
    Sends the salesperson back to the same scenario for another attempt.
    No new scenario is generated - just redirects to the session view.
    """
    return redirect('session', scenario_id=scenario_id)


def progress(request):
    """
    Displays all sessions with their scores over time.
    """
    sessions = SalesSession.objects.all().order_by('-created_at')

    return render(request, 'coaching/progress.html', {
        'sessions': sessions,
    })


def guide(request):
    """
    Displays the scoring guide so salespeople know the criteria
    before they practise.
    """
    return render(request, 'coaching/guide.html')
# Create your views here.
