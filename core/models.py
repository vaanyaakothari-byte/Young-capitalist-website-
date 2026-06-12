from django.db import models
from django.contrib.auth.models import User

class Investment(models.Model):
    INVESTMENT_TYPES = [
        ('STOCK', 'Stock'),
        ('COMMODITY', 'Commodity'),
        ('ETF', 'ETF'),
        ('MUTUAL_FUND', 'Mutual Fund'),
        ('BOND', 'Bond'),
        ('GOVERNMENT_SCHEME', 'Government Scheme'),
        ('INDEX', 'Index'),
        ('OTHER', 'Other'),
    ]
    name = models.CharField(max_length=100, unique=True)
    symbol = models.CharField(max_length=20, blank=True)
    investment_type = models.CharField(max_length=20, choices=INVESTMENT_TYPES, default='OTHER')
    
    current_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    open_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    high_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    low_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    previous_close = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    close_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    change = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    change_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    day_range = models.CharField(max_length=50, blank=True)
    week_range = models.CharField(max_length=50, blank=True)
    market_status = models.CharField(max_length=20, blank=True)
    last_updated = models.DateTimeField(null=True, blank=True)
    
    ai_data = models.JSONField(default=dict, blank=True)

    def __str__(self):
        if self.symbol:
            return f"{self.name} ({self.symbol})"
        return self.name


class DictionaryTerm(models.Model):
    term = models.CharField(max_length=100, unique=True)
    definition_simplified = models.TextField(blank=True, help_text="Simplified definitions for 14yo")
    example_scenario = models.TextField(blank=True, help_text="Real-world relatable scenario example")

    def __str__(self):
        return self.term


class NewsArticle(models.Model):
    headline = models.CharField(max_length=255)
    url = models.URLField(max_length=500, blank=True)
    source = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)
    cause_effect = models.TextField(blank=True, help_text="Cause and effect analysis")
    sector_affected = models.CharField(max_length=100, blank=True)
    published_at = models.DateTimeField(auto_now_add=True)
    affected_investments = models.ManyToManyField(Investment, blank=True)
    unlinked_investments_suggested = models.JSONField(default=list, blank=True, help_text="Suggested investments not yet in DB")
    ai_data = models.JSONField(default=dict, blank=True)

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
    ai_data = models.JSONField(default=dict, blank=True)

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
    ai_data = models.JSONField(default=dict, blank=True)

    def __str__(self):
        return f"{self.title} by {self.user.username} ({self.status})"
