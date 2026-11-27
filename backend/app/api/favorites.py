from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import delete, select

from app.api.deps import DB, CurrentUser
from app.models import Favorite, Listing
from app.schemas.listing import CardOut
from app.services.serialize import card, labels, source_states

router = APIRouter(prefix="/favorites", tags=["favorites"])
MAX_SAVED = 500


class Merge(BaseModel):
    ids: list[int] = Field(max_length=MAX_SAVED)


class FavoritesOut(BaseModel):
    ids: list[int]
    items: list[CardOut]


def _out(db, user_id: int) -> FavoritesOut:
    rows = db.scalars(select(Listing).join(Favorite, Favorite.listing_id == Listing.id)
                      .where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc())).all()
    states, lab = source_states(db), labels()
    return FavoritesOut(ids=[l.id for l in rows], items=[card(l, states, lab) for l in rows])


@router.get("", response_model=FavoritesOut)
def list_favorites(user: CurrentUser, db: DB):
    return _out(db, user.id)


@router.put("/{listing_id}", status_code=204)
def add_favorite(listing_id: int, user: CurrentUser, db: DB):
    if db.get(Listing, listing_id) is None:
        raise HTTPException(404, "Объявление не найдено")
    if db.get(Favorite, (user.id, listing_id)) is None:
        db.add(Favorite(user_id=user.id, listing_id=listing_id))
        db.commit()


@router.delete("/{listing_id}", status_code=204)
def remove_favorite(listing_id: int, user: CurrentUser, db: DB):
    db.execute(delete(Favorite).where(Favorite.user_id == user.id, Favorite.listing_id == listing_id))
    db.commit()


@router.post("/merge", response_model=FavoritesOut)
def merge_favorites(body: Merge, user: CurrentUser, db: DB):
    """Guests keep saved ids in localStorage; on login they are merged into the account."""
    have = set(db.scalars(select(Favorite.listing_id).where(Favorite.user_id == user.id)))
    valid = set(db.scalars(select(Listing.id).where(Listing.id.in_(body.ids))))
    for lid in valid - have:
        db.add(Favorite(user_id=user.id, listing_id=lid))
    db.commit()
    return _out(db, user.id)
