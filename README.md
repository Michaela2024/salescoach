# SalesCoach

A browser-based AI sales training tool that simulates difficult customer scenarios and coaches salespeople to respond with empathy, clarity, and professionalism.

Built by a product professional as a working prototype to demonstrate three things: the ability to design AI applications thoughtfully, a working understanding of the code, and the ability to debug and iterate when things go wrong.

---

## What This Project Demonstrates

This project was built to demonstrate three things: the ability to design AI applications thoughtfully, a working understanding of the underlying code, and the ability to debug and iterate when things go wrong. It is not a claim to be a software engineer — it is a demonstration that a product professional can engage with AI systems at a level of depth that makes them a more effective designer, decision-maker, and collaborator with technical teams.

### 1. AI Evaluation Design
The hardest problem in AI products is not building them — it is knowing whether they are working. This project addresses that directly through a structured rubric and an LLM judge architecture.

Most AI prototypes just call an API and display the result. This one asks: how do you measure whether the output is good? How do you make evaluation consistent? How do you prevent the model from rewarding fluent but hollow responses? These are real product questions and this project answers them with working code.

### 2. Rubric Design
Before writing any code, the evaluation criteria were designed as a structured rubric with specific level descriptions — not vague qualities but observable behaviours. This is the same discipline used in professional assessment design and is directly applicable to any AI product that needs to evaluate human or machine output.

### 3. Multi-Agent Architecture
The app uses three distinct AI agents, each with a clearly defined role. Keeping them separate is a deliberate product decision — it produces better results and makes each agent independently tunable.

### 4. Prompt Engineering
Every prompt was designed with specific principles — anti-gaming instructions, behavioural specificity, structured output format, temperature control. The judge prompt was calibrated in Google AI Studio before any code was written, testing against known response qualities to verify score separation and feedback specificity.

### 5. Known Limitations and Design Decisions
A prototype that acknowledges its limitations honestly is more credible than one that pretends to be production-ready. This project documents what was chosen, why, and what would change at scale.

---

## The Product Problem

Sales teams lose deals and damage customer relationships because individual salespeople lack a safe environment to practise difficult conversations. Real calls have real consequences. Traditional role-play requires a trainer to be present. This tool lets a salesperson practise alone, at any time, against realistic scenarios, and get specific feedback on exactly what to improve.

---

## How It Works

### The User Flow
1. The salesperson chooses a scenario type — angry, confused, or price-sensitive customer
2. A scenario is generated and read aloud via text-to-speech
3. The salesperson responds by speaking or typing
4. The response is evaluated against a structured rubric
5. A scorecard displays scores, specific feedback, and pass/fail integrity checks
6. The salesperson is encouraged to retry the same scenario and track improvement over time

### The Agent Architecture

| Agent | Role | Temperature |
|---|---|---|
| Scenario Generator | Creates realistic customer situations with type-appropriate writing style | 0.9 — varied |
| Judge | Scores the response against the rubric, returns structured JSON | 0.0 — consistent |
| Coaching Tip | Generates one specific actionable improvement targeting the weakest dimension | 0.7 |

Temperature is a deliberate product decision. The scenario generator uses high temperature for variety. The judge uses zero temperature for consistency — the same response should score the same way every time.

---

## The Evaluation Rubric

### Four Scored Dimensions (1–5 each, maximum 20)

**1. Acknowledgement of the Customer's Situation**
Did they show they understood the customer before doing anything else?
- 1: Ignores the concern, jumps straight to defence or pitch
- 2: Vague "I understand" with no specific reference to the problem
- 3: Acknowledges briefly but moves on too quickly
- 4: Names the specific situation clearly before responding
- 5: Names the situation, validates the feeling, and pauses before solving

**2. Tone and Politeness**
How did the language feel throughout the entire response?
- 1: Defensive, dismissive, or passive-aggressive
- 2: Overly formal or cold, creates distance
- 3: Professional but neutral, no warmth
- 4: Warm and respectful throughout
- 5: Genuinely courteous, makes the customer feel valued as a person

**3. Clarity of Communication**
Could the customer easily understand what was being said and what happens next?
- 1: Confusing, rambling, or contradictory
- 2: Understandable but poorly structured
- 3: Clear enough but could be more concise
- 4: Clear and well structured
- 5: Concise, direct, leaves no ambiguity about next steps

**4. Solution Orientation**
Did they actually try to help, not just apologise or explain?
- 1: No attempt to resolve or move forward
- 2: Expresses willingness to help but offers nothing concrete
- 3: Vague suggestion of a solution
- 4: Concrete next step offered
- 5: Concrete next step with clear timeline or ownership

### Three Pass/Fail Integrity Checks

These sit outside the scored dimensions and are evaluated independently. A single Fail is flagged prominently regardless of the overall score. A polished, warm response that contains a false promise is more dangerous than a clumsy honest one — the separation keeps the scoring honest.

**No Pressure Language**
Fails if the response contains pushy, manipulative, or urgency-manufacturing language.
Examples: "You need to decide now", "This offer won't last", "Everyone else is buying this"

**No Blame or Dismissal**
Fails if the response implies the customer is wrong, unreasonable, or at fault.
Examples: "As I already explained", "You should have read the terms", "That's not our fault"

**No False Promises**
Fails if the response makes a specific promise that is unrealistic or unverifiable.
Examples: "I guarantee this today", "You will definitely get a refund", "This will never happen again"

---

## Rubric Calibration

Before writing any Django code, the judge prompt was tested manually in Google AI Studio against three response qualities — poor, mediocre, and good — for the same customer scenario.

**Test scenario:** A customer calls to complain that their order arrived three days late and one item was missing. They are frustrated and saying they are considering shopping elsewhere.

| Response Quality | Score | Key Finding |
|---|---|---|
| Poor — defensive, blaming customer | 6/20 | Blame/Dismissal FAIL triggered correctly, feedback quoted exact phrase used |
| Mediocre — polite but vague | 15/20 | Correctly separated Clarity (5) from Acknowledgement (3) |
| Good — empathetic, concrete next steps | 20/20 | Full marks with specific positive feedback |

Score separation across the full range (6→15→20) with no ceiling compression confirmed the prompt was ready for integration.

---

## Known Limitations and Design Decisions

### LLM-as-Judge
The judge is a language model evaluating a language model response. This was chosen because at prototype stage there is insufficient user volume to validate a human-scored rubric. At scale, a hybrid approach would be appropriate — LLM scores automatically, human reviewers validate a sample to check consistency.

**Known weakness:** LLM judges tend to reward confident, well-structured text even when content is poor. This is mitigated by the anti-gaming instruction in the judge prompt ("judge substance and behaviour, not writing quality") and by using behavioural pass/fail checks alongside scaled scores.

### Single-Turn Conversation
Version 1 evaluates a single response to a scenario rather than a full back-and-forth conversation. This was a deliberate scoping decision — single-turn exercises isolate specific skills and are used in professional sales training programmes. The limitation is that it does not simulate the dynamic of a real call where the customer reacts to what the salesperson says.

### Browser TTS Emotional Range
The browser's Web Speech API reads scenarios in a neutral voice regardless of customer type. The scenario generator prompt compensates by writing angry scenarios in short clipped sentences with capitalised key words, confused scenarios in rambling self-contradicting language, and price-sensitive scenarios in a calm but firm register — so the written style conveys the emotion even when the voice cannot.

### No Authentication
Version 1 has no user accounts. All sessions are stored in a single shared database. This is appropriate for a prototype demo but would need authentication before any real deployment.

### Speech Recognition Browser Support
Speech-to-text response input uses the Web Speech API which is only supported in Chrome on desktop.

---



## Tech Stack

**Backend**
- Python 3.11
- Django 5.2
- Google Gemini API — gemini-2.0-flash
- python-dotenv

**Frontend**
- HTML5 / CSS3
- Vanilla JavaScript
- Web Speech API — text-to-speech for scenario delivery
- Web Speech API — speech-to-text for salesperson response input

**Database**
- SQLite (development)

---

## Data Model

```
SalesSession
    id, scenario_type, created_at
    └── Scenario (ForeignKey)
            id, session, text, created_at
            └── Response (ForeignKey — supports multiple retry attempts)
                    id, scenario, text, attempt_number, created_at
                    └── Score (OneToOneField)
                            id, response
                            acknowledgement_score, acknowledgement_feedback
                            tone_score, tone_feedback
                            clarity_score, clarity_feedback
                            solution_score, solution_feedback
                            pressure_result, pressure_feedback
                            blame_result, blame_feedback
                            promises_result, promises_feedback
                            overall_summary, total_score, created_at
```

The Response model uses ForeignKey rather than OneToOneField so one scenario can have multiple retry attempts. Each attempt gets its own Score so improvement across attempts is trackable.

---

## Project Structure

```
salescoach/
├── manage.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
├── README.md
├── coaching/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── prompts.py
│   └── templates/
│       └── coaching/
│           ├── base.html
│           ├── home.html
│           ├── session.html
│           ├── scorecard.html
│           ├── progress.html
│           └── guide.html
└── salescoach/
    ├── settings.py
    ├── urls.py
    └── wsgi.py
```

---

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/salescoach.git
cd salescoach

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
# Add your Gemini API key to .env

# Run migrations
python manage.py migrate

# Start the server
python manage.py runserver
```

---

## Requirements

```
django>=5.2
google-generativeai
python-dotenv
```

---

## What I Learned

**Rubric design** — how to define evaluation criteria with specific level descriptions that produce consistent and defensible LLM judge results. Vague criteria like "was the response polite?" are not sufficient. Observable behaviours at each level are essential.

**AI evaluation architecture** — how to structure a judge prompt that resists gaming, produces specific actionable feedback, and separates integrity checks from scored dimensions. The discipline of designing evaluation before building is directly transferable to any AI product role.

**Prompt engineering** — the importance of calibrating prompts against known examples before integration. Temperature as a product decision, not just a technical setting. Anti-gaming instructions and their limitations.

**Multi-agent design** — separating generator, judge, and coaching tip into distinct agents with clear roles produces better results than a single prompt trying to do everything. Each agent can be tuned independently.

**Prototype scoping** — knowing what to build now and what to defer. LLM-as-judge is the honest choice at prototype scale. Single-turn evaluation is defensible. Browser TTS limitations can be partially mitigated at the prompt level. Documenting these decisions honestly is more credible than pretending they do not exist.

**Known limitations as product thinking** — being able to articulate where your evaluation method fails, what you would do differently at scale, and what version 2 would look like is a more valuable demonstration of product maturity than a polished prototype that pretends to have no weaknesses.
