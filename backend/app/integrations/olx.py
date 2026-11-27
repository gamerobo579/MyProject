"""olx.kz — NOT scraped.

The official OLX Partner API (developer.olx.kz) lets an application manage only the adverts of the authorised
account ("Can I use API to read other people ads? It is not possible"). The public web endpoints are an
undocumented internal interface, phones sit behind login, and the site uses bot protection. A data
partnership / feed with OLX Group is required (OLX_FEED_URL); until then the source stays disabled.
"""
from app.config import get_settings
from app.integrations.feed import FeedAdapter


def build() -> FeedAdapter:
    return FeedAdapter(
        "olx", "olx.kz", get_settings().olx_feed_url,
        access="Только партнёрский фид OLX Group. Официальный Partner API не отдаёт чужие объявления.",
        why="Официальный API OLX не позволяет читать чужие объявления; нужен договор с OLX Group (OLX_FEED_URL).",
    )
