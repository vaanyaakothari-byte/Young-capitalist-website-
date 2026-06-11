from django.contrib import admin
from .models import Stock, DictionaryTerm, NewsArticle, Challenge, StudentResponse, ThesisReport

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ('ticker', 'company_name', 'price', 'market_cap', 'pe_ratio')
    search_fields = ('ticker', 'company_name')

@admin.register(DictionaryTerm)
class DictionaryTermAdmin(admin.ModelAdmin):
    list_display = ('term', 'definition_simplified')
    search_fields = ('term',)

@admin.register(NewsArticle)
class NewsArticleAdmin(admin.ModelAdmin):
    list_display = ('headline', 'sector_affected', 'published_at')
    search_fields = ('headline', 'sector_affected')
    filter_horizontal = ('affected_stocks',)

@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'concept', 'correct_option')
    search_fields = ('title', 'concept')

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
