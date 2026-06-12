import feedparser
import logging

logger = logging.getLogger(__name__)

class NewsFetcher:
    FEEDS = {
        'Economic Times': 'https://economictimes.indiatimes.com/markets/rssfeeds/19770215.cms',
        'Moneycontrol': 'https://www.moneycontrol.com/rss/marketreports.xml',
        'LiveMint': 'https://www.livemint.com/rss/markets',
        'Business Standard': 'https://www.business-standard.com/rss/markets-106.rss',
        'RBI & SEBI (Google News)': 'https://news.google.com/rss/search?q=RBI+OR+SEBI+OR+NSE+Announcements+when:1d&hl=en-IN&gl=IN&ceid=IN:en'
    }

    @staticmethod
    def fetch_all_feeds():
        articles = []
        for source, url in NewsFetcher.FEEDS.items():
            try:
                logger.info(f"Fetching from {source}: {url}")
                parsed = feedparser.parse(url)
                if parsed.bozo:
                    logger.warning(f"Malformed feed from {source}")
                
                for entry in parsed.entries[:5]:  # Get top 5 per feed to avoid overload
                    headline = entry.get('title', '')
                    link = entry.get('link', '')
                    
                    # Try to extract full content if available, fallback to summary
                    content_encoded = ''
                    if 'content' in entry and len(entry.content) > 0:
                        content_encoded = entry.content[0].get('value', '')
                    summary = entry.get('summary', '')
                    
                    final_content = content_encoded if len(content_encoded) > len(summary) else summary
                    
                    articles.append({
                        'source': source,
                        'headline': headline,
                        'summary': final_content,
                        'url': link,
                        'published_date': entry.get('published', '')
                    })
            except Exception as e:
                logger.exception(f"Error fetching from {source}: {e}")
        
        return articles
