import os
import logging
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import NewsArticle, Investment, Challenge
from core.services.news_fetcher import NewsFetcher
from core.ai_helpers import generate_news_impact, generate_challenge_from_news

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Fetches financial news via RSS, deduplicates, and enriches with Gemini AI'

    def handle(self, *args, **options):
        self.stdout.write("Starting automated news ingestion pipeline...")
        articles = NewsFetcher.fetch_all_feeds()
        
        saved_count = 0
        duplicate_count = 0
        error_count = 0

        # Deduplication time window
        recent_threshold = timezone.now() - timedelta(days=2)

        for article_data in articles:
            headline = article_data['headline']
            url = article_data['url']
            source = article_data['source']
            summary = article_data['summary']

            if not headline or not url:
                continue

            # 1. Deduplication Check
            if NewsArticle.objects.filter(url=url).exists():
                duplicate_count += 1
                continue
                
            # Naive similar headline check in last 48 hours
            if NewsArticle.objects.filter(headline__iexact=headline, published_at__gte=recent_threshold).exists():
                duplicate_count += 1
                continue

            # 2. AI Analysis
            try:
                self.stdout.write(f"Analyzing new article from {source}: {headline[:50]}...")
                ai_result = generate_news_impact(headline, summary)
                if not ai_result:
                    error_count += 1
                    continue
                
                india_relevance = ai_result.get('india_relevance', 0)
                if india_relevance < 70:
                    self.stdout.write(f"Skipping article due to low India relevance ({india_relevance}): {headline}")
                    continue

                # 3. Save to Database
                db_article = NewsArticle.objects.create(
                    headline=headline,
                    url=url,
                    source=source,
                    summary=summary,
                    cause_effect=ai_result.get('cause_effect', ''),
                    sector_affected=ai_result.get('sector_affected', ''),
                    ai_data=ai_result
                )

                # Link investments
                suggested_investments = ai_result.get('suggested_investments', [])
                unlinked = []
                for inv_name in suggested_investments:
                    inv = Investment.objects.filter(name__iexact=inv_name).first()
                    if not inv:
                        # Try symbol
                        inv = Investment.objects.filter(symbol__iexact=inv_name).first()
                    if inv:
                        db_article.affected_investments.add(inv)
                    else:
                        unlinked.append(inv_name)
                        
                if unlinked:
                    db_article.unlinked_investments_suggested = unlinked
                    db_article.save()
                
                saved_count += 1

                # 4. Challenge Generation Threshold Check
                importance = ai_result.get('importance_score', 0)
                # Generate a challenge if importance is > 75
                if importance >= 75:
                    self.stdout.write(f"High importance ({importance}) detected. Generating challenge...")
                    challenge_data = generate_challenge_from_news(headline, summary, ai_result.get('cause_effect', ''))
                    if challenge_data:
                        Challenge.objects.create(
                            title=challenge_data.get('title', 'Market Challenge'),
                            concept=headline[:100],  # Use headline snippet as concept
                            scenario_description=challenge_data.get('scenario_description', ''),
                            option_a=challenge_data.get('option_a', ''),
                            option_b=challenge_data.get('option_b', ''),
                            option_c=challenge_data.get('option_c', ''),
                            correct_option=challenge_data.get('correct_option', 'A'),
                            ideal_reasoning=challenge_data.get('ideal_reasoning', '')
                        )
            except Exception as e:
                logger.exception(f"Pipeline error for article {headline}: {e}")
                error_count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Pipeline Complete! Saved: {saved_count} | Duplicates skipped: {duplicate_count} | Errors: {error_count}"
        ))
