"""Source adapters: Korter parsing (incl. the "never extract a click-to-reveal phone" rule), robots.txt, feed-only sources."""
import json

import pytest

from app.integrations import get_adapters
from app.integrations.base import SourceError
from app.integrations.http import Robots
from app.integrations.korter import is_live, merge_detail, parse_state, summary_to_listing

# Same shape as the objects Korter embeds in its public pages (values are test values).
SUMMARY = {
    "objectId": 111, "link": "/продажа-квартир-алматы/111", "price": 41_600_000, "currency": "KZT", "section": "sale",
    "propertyType": "flat", "propertyTypeRoomCountLabel": "3-комнатная квартира", "roomCount": 3, "area": 82.6,
    "address": "Утеген батыра, 7/9", "subLocalityNominative": "Жетысуский", "floorNumbers": ["4"], "house": {"floorCount": 9},
    "building": {"name": "ЖК Тест", "position": {"lat": 43.25, "lng": 76.9}}, "actualizeTime": "2026-11-27T10:00:00+00:00",
    "mediaSrc": {"default": {"x1": "https://example.test/a.jpg", "x2": "https://example.test/a2.jpg"}},
}
DETAIL = {"store": {"layout": {"description": " Описание ", "publishTime": "2026-11-20T10:00:00+00:00", "available": "yes",
                               "publicationStatus": "published", "isHidden": False, "builtYear": 2019, "hasBalcony": True,
                               "kitchenArea": 11.5, "images": []},
                    "seller": {"name": "Тест Продавец", "sellerType": "agent", "phones": ["+77000000000"],
                               "agency": {"name": "Тест Агентство"}}}}


def test_summary_uses_source_coordinates_and_ids():
    it = summary_to_listing(SUMMARY, "Алматы")
    assert (it.source, it.source_id, it.tx, it.property_type) == ("korter", "111", "sale", "apartment")
    assert (it.lat, it.lon, it.geo_precision, it.geo_source) == (43.25, 76.9, "building", "source")
    assert it.source_url.startswith("https://korter.kz/") and it.floor == 4 and it.floors_total == 9
    assert it.district == "Жетысуский район"


def test_summary_without_coordinates_has_no_location():
    s = {**SUMMARY, "building": {"name": "ЖК Тест"}}
    it = summary_to_listing(s, "Алматы")
    assert it.lat is None and it.geo_precision == "none"


def test_hidden_phone_is_never_extracted():
    """Korter ships the number in its page state but shows it only after a click: we must not read it."""
    it = merge_detail(summary_to_listing(SUMMARY, "Алматы"), DETAIL)
    assert it.seller_phone is None and it.phone_policy == "hidden_by_source"
    assert it.seller_name == "Тест Продавец" and it.seller_type == "agent" and it.agency_name == "Тест Агентство"
    assert it.area_kitchen == 11.5 and it.build_year == 2019 and it.description == "Описание"


def test_no_seller_phone_means_no_policy_flag():
    d = json.loads(json.dumps(DETAIL))
    d["store"]["seller"]["phones"] = []
    assert merge_detail(summary_to_listing(SUMMARY, "Алматы"), d).phone_policy is None


@pytest.mark.parametrize("patch,live", [({}, True), ({"available": "no"}, False), ({"publicationStatus": "draft"}, False), ({"isHidden": True}, False)])
def test_is_live(patch, live):
    d = json.loads(json.dumps(DETAIL))
    d["store"]["layout"].update(patch)
    assert is_live(d) is live
    assert is_live({}) is False


def test_parse_state_and_layout_change_detection():
    html = '<html><script>window.INITIAL_STATE = {"a": {"b": [1, 2]}};window.x=1</script></html>'
    assert parse_state(html) == {"a": {"b": [1, 2]}}
    with pytest.raises(SourceError):
        parse_state("<html>no state here</html>")
    with pytest.raises(SourceError):
        parse_state("<script>window.INITIAL_STATE = {broken</script>")


ROBOTS = """User-agent: *
Disallow: /api/
Disallow: /*?utm_
Disallow: /private$
Allow: /api/public
"""


def test_robots_rules():
    r = Robots(ROBOTS)
    assert r.allowed("/продажа-квартир-алматы") and r.allowed("/api/public/x")
    assert not r.allowed("/api/secret") and not r.allowed("/page?utm_source=x") and not r.allowed("/private")
    assert r.allowed("/private/ok")                                   # `$` anchors the rule
    assert Robots("").allowed("/anything")                            # no robots.txt = nothing disallowed


def test_robots_specific_agent_group_wins():
    r = Robots("User-agent: qonysbot\nDisallow: /\n\nUser-agent: *\nAllow: /\n")
    assert not r.allowed("/x")


def test_closed_sources_are_visibly_disabled_not_faked():
    ad = get_adapters()
    assert ad["krisha"].status()["state"] == "requires_authorization"
    assert ad["olx"].status()["state"] == "requires_authorization"
    assert ad["korter"].status()["state"] == "disabled"               # opt-in via KORTER_ENABLED
    assert "KRISHA_FEED_URL" in ad["krisha"].status()["detail"] and "OLX_FEED_URL" in ad["olx"].status()["detail"]


def test_user_agent_identifies_the_crawler():
    from app.config import get_settings
    ua = get_settings().user_agent
    assert ua.startswith("QonysBot/") and "contact" in ua and "http" in ua
