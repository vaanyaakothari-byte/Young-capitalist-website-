from django.contrib import admin, messages
from .models import Investment, DictionaryTerm, NewsArticle, Challenge, StudentResponse, ThesisReport
from .ai_helpers import (
    generate_investment_profile,
    generate_dictionary_definition,
    generate_news_impact,
    generate_challenge,
)

@admin.action(description="Generate AI Profile")
def generate_investment_content(modeladmin, request, queryset):
    for investment in queryset:
        profile = generate_investment_profile(investment.name)
        if "symbol" in profile and not investment.symbol:
            investment.symbol = profile["symbol"]
        if "investment_type" in profile:
            investment.investment_type = profile["investment_type"]
        investment.ai_data = profile
        investment.save()
    messages.success(request, "AI profile generated for selected investments.")

from .services.market_data import fetch_market_data_for_investment

@admin.action(description="Fetch Market Data")
def fetch_market_data_action(modeladmin, request, queryset):
    for investment in queryset:
        if investment.symbol:
            success = fetch_market_data_for_investment(investment)
            if not success:
                messages.warning(request, f"Failed to fetch data for {investment.name}")
    messages.success(request, "Market data fetched where possible.")

from django.urls import path
from django.shortcuts import render, redirect

@admin.register(Investment)
class InvestmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'symbol', 'investment_type', 'current_price')
    search_fields = ('name', 'symbol')
    actions = [generate_investment_content, fetch_market_data_action]
    change_list_template = "admin/investment_changelist.html"

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('generate-from-name/', self.admin_site.admin_view(self.generate_investment_view), name='generate_investment_from_name'),
        ]
        return custom_urls + urls

    def generate_investment_view(self, request):
        if request.method == "POST":
            name = request.POST.get("investment_name")
            if name:
                inv, created = Investment.objects.get_or_create(name=name)
                # Generate AI profile
                profile = generate_investment_profile(name)
                if "symbol" in profile and not inv.symbol:
                    inv.symbol = profile["symbol"]
                if "investment_type" in profile:
                    inv.investment_type = profile["investment_type"]
                inv.ai_data = profile
                inv.save()
                
                # Fetch Market Data
                if inv.symbol:
                    fetch_market_data_for_investment(inv)
                
                messages.success(request, f"Successfully generated investment: {inv.name}")
                return redirect('admin:core_investment_changelist')
        
        context = dict(self.admin_site.each_context(request))
        return render(request, "admin/generate_investment.html", context)

@admin.action(description="Generate AI Content")
def generate_dictionary_content(modeladmin, request, queryset):
    for term in queryset:
        if not term.definition_simplified:
            data = generate_dictionary_definition(term.term)
            term.definition_simplified = data.get("definition_simplified", "")
            term.example_scenario = data.get("example_scenario", "")
            term.save()
    messages.success(request, "AI content generated for selected dictionary terms.")

@admin.register(DictionaryTerm)
class DictionaryTermAdmin(admin.ModelAdmin):
    list_display = ('term', 'definition_simplified')
    search_fields = ('term',)
    actions = [generate_dictionary_content]

@admin.action(description="Generate AI Content & Link Stocks")
def generate_news_content(modeladmin, request, queryset):
    for article in queryset:
        # Generate impact and stock associations in a single API call
        data = generate_news_impact(article.headline)
        if data:
            article.cause_effect = data.get("cause_effect", "")
            article.sector_affected = data.get("sector_affected", "")
            article.ai_data = data
            article.save()
            
            suggested = data.get("suggested_investments", [])
        for name in suggested:
            inv = Investment.objects.filter(name__iexact=name).first()
            if not inv:
                inv = Investment.objects.filter(symbol__iexact=name).first()
            if inv:
                article.affected_investments.add(inv)
    messages.success(request, "AI content and associations generated for selected news articles.")

@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('headline', 'sector_affected', 'published_at')
    search_fields = ('headline', 'sector_affected')
    filter_horizontal = ('affected_investments',)
    readonly_fields = ('unlinked_investments_suggested',)
    actions = [generate_news_content]

@admin.action(description="Generate AI Content")
def generate_challenge_content(modeladmin, request, queryset):
    for challenge in queryset:
        if not challenge.scenario_description:
            data = generate_challenge(challenge.concept)
            challenge.title = data.get("title", f"{challenge.concept} Challenge")
            challenge.scenario_description = data.get("scenario_description", "")
            challenge.option_a = data.get("option_a", "")
            challenge.option_b = data.get("option_b", "")
            challenge.option_c = data.get("option_c", "")
            challenge.correct_option = data.get("correct_option", "A")
            challenge.ideal_reasoning = data.get("ideal_reasoning", "")
            challenge.save()
    messages.success(request, "AI content generated for selected challenges.")

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'concept', 'correct_option')
    search_fields = ('title', 'concept')
    actions = [generate_challenge_content]

@admin.register(StudentResponse)
class StudentResponseAdmin(admin.ModelAdmin):
    list_display = ('user', 'challenge', 'score', 'submitted_at')
    list_filter = ('score', 'submitted_at')
    search_fields = ('user__username', 'challenge__title')
    fields = ('user', 'challenge', 'selected_option', 'student_reasoning', 'score', 'admin_feedback')

@admin.register(ThesisReport)
class ThesisReportAdmin(admin.ModelAdmin):
    list_display = ('title', 'user', 'status', 'submitted_at', 'updated_at')
    list_filter = ('status', 'submitted_at')
    search_fields = ('title', 'user__username', 'topic')
    fields = ('user', 'title', 'topic', 'report_file', 'status', 'admin_feedback')
