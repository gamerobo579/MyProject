"""krisha.kz — NOT scraped.

User agreement (krisha.kz/content/special/agreement, §5.4–5.5) forbids copying/extracting ads, texts and photos
by hand or by software without written permission of Kolesa, and robots.txt blocks /ajax/ and the phone
endpoints. There is no public read API. The only supported route is an authorised feed (KRISHA_FEED_URL)
issued by Kolesa / a partner agency. Until it is configured the source stays visibly disabled.
"""
from app.config import get_settings
from app.integrations.feed import FeedAdapter


def build() -> FeedAdapter:
    return FeedAdapter(
        "krisha", "krisha.kz", get_settings().krisha_feed_url,
        access="Только авторизованный фид (письменное разрешение Kolesa). Парсинг сайта запрещён условиями.",
        why="Нужно письменное разрешение Kolesa / партнёрский фид (KRISHA_FEED_URL). Условия krisha.kz запрещают автоматический сбор объявлений.",
    )
