from django.db import models
from django.contrib.auth.models import User
from .ai_helpers import (
    generate_stock_bio,
    generate_dictionary_definition,
    generate_news_impact,
    generate_challenge,
)

class Stock(models.Model):
    ticker = models.CharField(max_length=10, unique=True)
    company_name = models.CharField(max_length=100)
    bio_what = models.TextField(blank=True, help_text="What does this company do?")
    bio_why = models.TextField(blank=True, help_text="Why does this company matter?")
    bio_how = models.TextField(blank=True, help_text="How does this company make money?")
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    pe_ratio = models.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    market_cap = models.CharField(max_length=50, blank=True, help_text="e.g. $2.5 Trillion")
    metrics_context = models.TextField(blank=True, help_text="Plain English metrics explanation")

    def save(self, *args, **kwargs):
        if not self.bio_what:
            bio = generate_stock_bio(self.ticker, self.company_name)
            self.bio_what = bio.get("what_it_does", "")
            self.bio_why = bio.get("why_it_matters", "")
            self.bio_how = bio.get("how_it_makes_money", "")
            self.metrics_context = bio.get("metrics_context", "")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.company_name} ({self.ticker})"


class DictionaryTerm(models.Model):
    term = models.CharField(max_length=100, unique=True)
    definition_simplified = models.TextField(blank=True, help_text="Simplified definitions for 14yo")
    example_scenario = models.TextField(blank=True, help_text="Real-world relatable scenario example")

    def save(self, *args, **kwargs):
        if not self.definition_simplified:
            data = generate_dictionary_definition(self.term)
            self.definition_simplified = data.get("definition_simplified", "")
            self.example_scenario = data.get("example_scenario", "")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.term


class NewsArticle(models.Model):
    headline = models.CharField(max_length=255)
    url = models.URLField(max_length=500, blank=True)
    cause_effect = models.TextField(blank=True, help_text="Cause and effect analysis")
    sector_affected = models.CharField(max_length=100, blank=True)
    published_at = models.DateTimeField(auto_now_add=True)
    affected_stocks = models.ManyToManyField(Stock, blank=True)

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        if not self.cause_effect:
            data = generate_news_impact(self.headline)
            self.cause_effect = data.get("cause_effect", "")
            self.sector_affected = data.get("sector_affected", "")
        super().save(*args, **kwargs)
        
        # Post-save stock association
        if is_new:
            data = generate_news_impact(self.headline)
            suggested = data.get("suggested_stocks", [])
            for ticker in suggested:
                try:
                    stock = Stock.objects.get(ticker__iexact=ticker)
                    self.affected_stocks.add(stock)
                except Stock.DoesNotExist:
                    pass

    def __str__(self):
        return self.headline


class Challenge(models.Model):
    title = models.CharField(max_length=150, blank=True)
    concept = models.CharField(max_length=100, help_text="e.g. Inflation, Interest Rates")
    scenario_description = models.TextField(blank=True, help_text="Detailed scenario description")
    option_a = models.CharField(max_length=255, blank=True)
    option_b = models.CharField(max_length=255, blank=True)
    option_c = models.CharField(max_length=255, blank=True)
    correct_option = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C')], default='A')
    ideal_reasoning = models.TextField(blank=True, help_text="Why the correct option is correct")

    def save(self, *args, **kwargs):
        if not self.scenario_description:
            data = generate_challenge(self.concept)
            self.title = data.get("title", f"{self.concept} Challenge")
            self.scenario_description = data.get("scenario_description", "")
            self.option_a = data.get("option_a", "")
            self.option_b = data.get("option_b", "")
            self.option_c = data.get("option_c", "")
            self.correct_option = data.get("correct_option", "A")
            self.ideal_reasoning = data.get("ideal_reasoning", "")
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.concept})"


class StudentResponse(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    challenge = models.ForeignKey(Challenge, on_delete=models.CASCADE)
    selected_option = models.CharField(max_length=1, choices=[('A', 'A'), ('B', 'B'), ('C', 'C')])
    student_reasoning = models.TextField(help_text="Student's explanation of why they chose this option")
    score = models.IntegerField(default=0, help_text="Reasoning calibration score 1-100")
    admin_feedback = models.TextField(blank=True, help_text="Admin calibration feedback")
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'challenge')

    def __str__(self):
        return f"{self.user.username} - {self.challenge.title}"


class ThesisReport(models.Model):
    STATUS_CHOICES = [
        ('Draft', 'Draft'),
        ('Revision_1', 'Revision 1'),
        ('Revision_2', 'Revision 2'),
        ('Published', 'Published'),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    topic = models.CharField(max_length=100)
    report_file = models.FileField(upload_to='reports/', help_text="Upload your PDF report")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Draft')
    admin_feedback = models.TextField(blank=True, help_text="Admin revision feedback")
    submitted_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} by {self.user.username} ({self.status})"
