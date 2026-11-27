"""Registry of listing sources. Add a new source = write an Adapter and list it here."""
from app.integrations import krisha, olx
from app.integrations.base import Adapter
from app.integrations.feed import extra_feeds
from app.integrations.korter import KorterAdapter


def get_adapters() -> dict[str, Adapter]:
    adapters: list[Adapter] = [KorterAdapter(), krisha.build(), olx.build(), *extra_feeds()]
    return {a.name: a for a in adapters}
