"""Application settings. Everything comes from environment variables / .env (see ../.env.example)."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(ROOT / ".env", ROOT / "backend" / ".env"), extra="ignore")

    database_url: str = f"sqlite:///{ROOT / 'backend' / 'qonys.db'}"
    secret_key: str = "dev-only-change-me"
    admin_token: str = ""                      # protects /api/admin/*; empty = admin API disabled
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    contact: str = "hello@qonys.kz"            # shown in the crawler User-Agent
    site_url: str = "https://qonys.kz"

    # --- synchronisation -------------------------------------------------
    sync_enabled: bool = True                  # run the background loop inside the API process
    sync_interval_min: int = 60
    stale_after_hours: int = 72                # not re-verified for this long => "may be outdated"

    # --- Korter (public pages, identified crawler; see README "Источники") ---
    korter_enabled: bool = False
    korter_cities: str = "almaty,astana"
    korter_categories: str = "apartment"       # apartment,house,land,commercial
    korter_max_pages: int = 3                  # listing pages per city/category per run
    korter_max_details: int = 60               # new detail pages fetched per run
    korter_reverify: int = 40                  # oldest listings re-checked per run
    korter_delay_s: float = 1.5                # pause between requests to the source

    # --- authorised feeds (YRL XML / JSON), one URL per source ---------------
    krisha_feed_url: str = ""
    olx_feed_url: str = ""
    extra_feeds: str = ""                      # "name=https://url,other=https://url"

    # --- Yandex / OSM / air quality --------------------------------------
    yandex_geocoder_key: str = ""              # server-side only (HTTP Geocoder)
    overpass_urls: str = "https://overpass-api.de/api/interpreter,https://maps.mail.ru/osm/tools/overpass/api/interpreter"
    nominatim_url: str = "https://nominatim.openstreetmap.org/search"
    sensor_community_url: str = "https://data.sensor.community/static/v2/data.24h.json"
    open_meteo_aq_url: str = "https://air-quality-api.open-meteo.com/v1/air-quality"
    usd_kzt_fallback: float = 0.0              # used only if the National Bank rate is unreachable (0 = unknown)

    enrich_per_run: int = 150                  # listings enriched per sync cycle
    env_ttl_hours: int = 6

    @property
    def user_agent(self) -> str:
        return f"QonysBot/0.1 (+{self.site_url}/about; aggregator; contact {self.contact})"

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
