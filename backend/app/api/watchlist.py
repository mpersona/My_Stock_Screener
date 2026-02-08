"""
Watchlist API endpoints.

Provides CRUD operations for managing the stock watchlist.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import io
import csv

from app.core.database import get_db
from app.models.watchlist import WatchlistItem

router = APIRouter()


# Pydantic models for request/response validation
class WatchlistCreate(BaseModel):
    """Schema for creating a new watchlist item."""
    ticker: str
    sector: Optional[str] = None
    entry_trigger: Optional[str] = None
    stop_level: Optional[float] = None
    target_price: Optional[float] = None
    notes: Optional[str] = None
    rating: Optional[int] = None


class WatchlistUpdate(BaseModel):
    """Schema for updating an existing watchlist item."""
    sector: Optional[str] = None
    entry_trigger: Optional[str] = None
    stop_level: Optional[float] = None
    target_price: Optional[float] = None
    notes: Optional[str] = None
    rating: Optional[int] = None


@router.get("")
async def get_watchlist(
    db: AsyncSession = Depends(get_db),
):
    """
    Get all items in the watchlist.
    """
    result = await db.execute(select(WatchlistItem).order_by(WatchlistItem.added_date.desc()))
    items = result.scalars().all()
    return {
        "items": [item.to_dict() for item in items],
        "count": len(items),
    }


@router.post("")
async def add_to_watchlist(
    item: WatchlistCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Add a new stock to the watchlist.
    """
    # Check if ticker already exists
    existing = await db.execute(
        select(WatchlistItem).where(WatchlistItem.ticker == item.ticker.upper())
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"Ticker {item.ticker} already in watchlist")

    new_item = WatchlistItem(
        ticker=item.ticker.upper(),
        sector=item.sector,
        entry_trigger=item.entry_trigger,
        stop_level=item.stop_level,
        target_price=item.target_price,
        notes=item.notes,
        rating=item.rating,
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)

    return {"message": "Added to watchlist", "item": new_item.to_dict()}


@router.get("/{item_id}")
async def get_watchlist_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a specific watchlist item by ID.
    """
    result = await db.execute(select(WatchlistItem).where(WatchlistItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")
    return item.to_dict()


@router.put("/{item_id}")
async def update_watchlist_item(
    item_id: int,
    update: WatchlistUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing watchlist item.
    """
    result = await db.execute(select(WatchlistItem).where(WatchlistItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")

    # Update only provided fields
    update_data = update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)

    await db.commit()
    await db.refresh(item)

    return {"message": "Updated", "item": item.to_dict()}


@router.delete("/{item_id}")
async def delete_watchlist_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
):
    """
    Remove an item from the watchlist.
    """
    result = await db.execute(select(WatchlistItem).where(WatchlistItem.id == item_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Watchlist item not found")

    await db.delete(item)
    await db.commit()

    return {"message": "Deleted", "ticker": item.ticker}


@router.get("/export/csv")
async def export_watchlist_csv(
    db: AsyncSession = Depends(get_db),
):
    """
    Export the watchlist as a CSV file.
    """
    result = await db.execute(select(WatchlistItem).order_by(WatchlistItem.added_date.desc()))
    items = result.scalars().all()

    # Create CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # Header row
    writer.writerow([
        "Ticker", "Sector", "Entry Trigger", "Stop Level",
        "Target Price", "Notes", "Rating", "Added Date"
    ])

    # Data rows
    for item in items:
        writer.writerow([
            item.ticker,
            item.sector or "",
            item.entry_trigger or "",
            item.stop_level or "",
            item.target_price or "",
            item.notes or "",
            item.rating or "",
            item.added_date.strftime("%Y-%m-%d") if item.added_date else "",
        ])

    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=watchlist_{datetime.now().strftime('%Y%m%d')}.csv"}
    )
