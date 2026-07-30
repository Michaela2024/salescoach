from django.db import models

# Create your models here.
from django.db import models


class SalesSession(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    scenario_type = models.CharField(max_length=50)

    def __str__(self):
        return f"Session {self.id} - {self.scenario_type} - {self.created_at.strftime('%d %b %Y %H:%M')}"


class Scenario(models.Model):
    session = models.ForeignKey(
        SalesSession,
        on_delete=models.CASCADE,
        related_name='scenarios'
    )
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Scenario for Session {self.session.id}"


class Response(models.Model):
    scenario = models.ForeignKey(
        Scenario,
        on_delete=models.CASCADE,
        related_name='responses'
    )
    text = models.TextField()
    attempt_number = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Attempt {self.attempt_number} for Scenario {self.scenario.id}"


class Score(models.Model):
    response = models.OneToOneField(
        Response,
        on_delete=models.CASCADE,
        related_name='score'
    )

    # Four scored dimensions
    acknowledgement_score = models.IntegerField()
    acknowledgement_feedback = models.TextField()

    tone_score = models.IntegerField()
    tone_feedback = models.TextField()

    clarity_score = models.IntegerField()
    clarity_feedback = models.TextField()

    solution_score = models.IntegerField()
    solution_feedback = models.TextField()

    # Three pass/fail checks
    pressure_result = models.CharField(max_length=4)
    pressure_feedback = models.TextField()

    blame_result = models.CharField(max_length=4)
    blame_feedback = models.TextField()

    promises_result = models.CharField(max_length=4)
    promises_feedback = models.TextField()

    # Summary and total
    overall_summary = models.TextField()
    total_score = models.IntegerField()
    coaching_tip = models.TextField(default='')

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Score {self.total_score}/20 for Response {self.response.id}"