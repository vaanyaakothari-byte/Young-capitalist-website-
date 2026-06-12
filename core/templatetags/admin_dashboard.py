from django import template
from core.models import Investment, NewsArticle, Challenge, DictionaryTerm

register = template.Library()

@register.inclusion_tag('admin/dashboard_metrics.html')
def get_dashboard_metrics():
    return {
        'total_investments': Investment.objects.count(),
        'total_news': NewsArticle.objects.count(),
        'total_challenges': Challenge.objects.count(),
        'total_dictionary_terms': DictionaryTerm.objects.count(),
        'last_news_article': NewsArticle.objects.order_by('-published_at').first()
    }
