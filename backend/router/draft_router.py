"""
draft_router.py — Persistent Chat Draft Router for NEXUS AI
Handles:
  - PUT /drafts/{chat_id} — create or update the authenticated user's draft.
  - GET /drafts/{chat_id} — retrieve the authenticated user's draft.
  - DELETE /drafts/{chat_id} — delete the authenticated user's draft.
  - GET /drafts — retrieve all drafts for the authenticated user.
"""

from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field

from database import get_draft_collection
from auth import get_current_user
from router.schemas import (
    SaveDraftRequest,
    DraftResponse,
    DeleteDraftResponse
)

router = APIRouter(prefix="/drafts", tags=["Drafts"])


# -------------------------------------------------------------
# 1. Create or Update Draft (PUT /drafts/{chat_id})
# -------------------------------------------------------------
@router.put(
    "/{chat_id}",
    response_model=DraftResponse,
    summary="Create or update persistent draft for a conversation"
)
async def save_or_update_draft(
    chat_id: str,
    payload: SaveDraftRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Creates or updates a persistent draft for the authenticated user and specified conversation.
    Supports both saved chat IDs and temporary/new conversation identifiers (e.g., 'new').
    """
    clean_chat_id = chat_id.strip()
    if not clean_chat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="chat_id cannot be blank."
        )

    user_id = str(current_user["_id"])
    drafts = get_draft_collection()
    now = datetime.now(timezone.utc)
    raw_text = payload.draft_text

    filter_query = {"user_id": user_id, "chat_id": clean_chat_id}

    # If draft text is completely empty or stripped to empty, clean it up from DB
    if not raw_text.strip():
        await drafts.delete_one(filter_query)
        return DraftResponse(
            user_id=user_id,
            chat_id=clean_chat_id,
            draft_text="",
            updated_at=now.isoformat()
        )

    update_doc = {
        "user_id": user_id,
        "chat_id": clean_chat_id,
        "draft_text": raw_text,
        "updated_at": now
    }
    await drafts.update_one(filter_query, {"$set": update_doc}, upsert=True)

    return DraftResponse(
        user_id=user_id,
        chat_id=clean_chat_id,
        draft_text=raw_text,
        updated_at=now.isoformat()
    )


# -------------------------------------------------------------
# 2. Retrieve Draft (GET /drafts/{chat_id})
# -------------------------------------------------------------
@router.get(
    "/{chat_id}",
    response_model=DraftResponse,
    summary="Retrieve persistent draft for a conversation"
)
async def get_draft(
    chat_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Retrieves the persistent draft for the authenticated user and specified conversation.
    Returns 404 if no draft exists.
    """
    clean_chat_id = chat_id.strip()
    if not clean_chat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="chat_id cannot be blank."
        )

    user_id = str(current_user["_id"])
    drafts = get_draft_collection()

    doc = await drafts.find_one({"user_id": user_id, "chat_id": clean_chat_id})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Draft not found."
        )

    ts = doc.get("updated_at")
    ts_str = ts.isoformat() if isinstance(ts, datetime) else str(ts) if ts else None

    return DraftResponse(
        user_id=user_id,
        chat_id=clean_chat_id,
        draft_text=doc.get("draft_text", ""),
        updated_at=ts_str
    )


# -------------------------------------------------------------
# 3. Delete Draft (DELETE /drafts/{chat_id})
# -------------------------------------------------------------
@router.delete(
    "/{chat_id}",
    response_model=DeleteDraftResponse,
    summary="Delete persistent draft for a conversation"
)
async def delete_draft(
    chat_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Deletes the persistent draft for the authenticated user and specified conversation.
    Idempotent operation: succeeds even if the draft does not exist.
    """
    clean_chat_id = chat_id.strip()
    if not clean_chat_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="chat_id cannot be blank."
        )

    user_id = str(current_user["_id"])
    drafts = get_draft_collection()

    await drafts.delete_one({"user_id": user_id, "chat_id": clean_chat_id})

    return DeleteDraftResponse(
        success=True,
        message="Draft deleted successfully.",
        chat_id=clean_chat_id
    )


# -------------------------------------------------------------
# 4. List All User Drafts (GET /drafts)
# -------------------------------------------------------------
@router.get(
    "",
    response_model=List[DraftResponse],
    summary="Retrieve all persistent drafts for authenticated user"
)
async def get_all_drafts(
    current_user: dict = Depends(get_current_user)
):
    """
    Retrieves all persistent drafts belonging to the authenticated user across conversations.
    """
    user_id = str(current_user["_id"])
    drafts = get_draft_collection()

    cursor = drafts.find({"user_id": user_id})
    docs = await cursor.to_list(length=200)

    result = []
    for d in docs:
        ts = d.get("updated_at")
        ts_str = ts.isoformat() if isinstance(ts, datetime) else str(ts) if ts else None
        result.append(DraftResponse(
            user_id=user_id,
            chat_id=d.get("chat_id", ""),
            draft_text=d.get("draft_text", ""),
            updated_at=ts_str
        ))
    return result

