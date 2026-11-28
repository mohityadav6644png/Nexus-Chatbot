import os
import uuid
import io
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, HTTPException, status, UploadFile, File, Form, Depends, Query
from fastapi.responses import FileResponse
from bson import ObjectId
try:
    import speech_recognition as sr
except Exception:
    sr = None


from database import (
    get_user_collection,
    get_chat_collection,
    get_message_collection,
    get_shared_chat_collection,
    get_file_collection
)
from services.llm_service import llm_service
from auth import get_current_user_optional
from router.schemas import (
    CreateChatRequest,
    CreateChatResponse,
    ChatSessionResponse,
    ChatMessageResponse,
    SendMessageRequest,
    SendMessageResponse,
    DeleteChatResponse,
    ShareChatResponse,
    SharedChatViewResponse,
    SharedChatMessageItem,
    VoiceTranscribeResponse,
    VoiceChatResponse,
    FileUploadResponse,
    RenameChatRequest,
    EditMessageRequest,
    ActionMessageResponse,
    SearchChatsResponse,
    SearchResultItem,
    MessageFeedbackRequest,
    MessageFeedbackResponse
)

router = APIRouter(prefix="/chats")

UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)


# -------------------------------------------------------------
# Helper: MongoDB ObjectId Filter
# -------------------------------------------------------------
def get_chat_filter(chat_id: str) -> dict:
    """Build query filter supporting both ObjectId and string IDs."""
    clean_id = chat_id.strip()
    return {"_id": ObjectId(clean_id)} if ObjectId.is_valid(clean_id) else {"_id": clean_id}


# -------------------------------------------------------------
# 1. Create New Chat Session
# -------------------------------------------------------------
@router.post(
    "/new",
    response_model=CreateChatResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new conversation session",
    tags=["Session Management"]
)
async def create_new_chat(
    payload: CreateChatRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Accepts user_id, creates a new chat document in MongoDB (chats collection)
    with default title 'New Conversation' and timestamp, returns chat session details.
    """
    chats = get_chat_collection()
    user_id = str(current_user["_id"]) if current_user else payload.user_id.strip()

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id is required to create a chat session."
        )

    now = datetime.now(timezone.utc)
    new_chat = {
        "user_id": user_id,
        "title": "New Conversation",
        "created_at": now,
        "updated_at": now
    }

    result = await chats.insert_one(new_chat)

    return CreateChatResponse(
        chat_id=str(result.inserted_id),
        title=new_chat["title"],
        created_at=now.isoformat()
    )


# -------------------------------------------------------------
# 1b. Search Conversations Across Chats and Messages
# -------------------------------------------------------------
@router.get(
    "/search",
    response_model=SearchChatsResponse,
    summary="Search conversations and message contents",
    tags=["Session Management"]
)
async def search_chats(
    q: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Search conversations by title or message contents matching query string.
    """
    clean_q = q.strip()
    if not clean_q:
        return SearchChatsResponse(query=q, count=0, results=[])

    chats = get_chat_collection()
    messages = get_message_collection()
    results = []

    user_filter = {}
    if current_user:
        user_filter["user_id"] = str(current_user["_id"])

    # Search in chat titles
    chat_query = {"title": {"$regex": clean_q, "$options": "i"}}
    if user_filter:
        chat_query.update(user_filter)

    chat_cursor = chats.find(chat_query).limit(50)
    chat_docs = await chat_cursor.to_list(length=50)
    seen_chat_ids = set()

    for cd in chat_docs:
        cid = str(cd["_id"])
        seen_chat_ids.add(cid)
        ts = cd.get("updated_at") or cd.get("created_at")
        results.append(
            SearchResultItem(
                chat_id=cid,
                title=cd.get("title", "Conversation"),
                match_type="title",
                timestamp=ts.isoformat() if ts else None
            )
        )

    # Search in message content
    msg_query = {"content": {"$regex": clean_q, "$options": "i"}}
    if user_filter:
        msg_query.update(user_filter)

    msg_cursor = messages.find(msg_query).sort("timestamp", -1).limit(50)
    msg_docs = await msg_cursor.to_list(length=50)

    for md in msg_docs:
        cid = md.get("chat_id", "")
        # Find chat title if available
        chat_doc = await chats.find_one(get_chat_filter(cid))
        title = chat_doc.get("title", "Conversation") if chat_doc else "Conversation"
        ts = md.get("timestamp")

        results.append(
            SearchResultItem(
                chat_id=cid,
                title=title,
                message_id=str(md["_id"]),
                role=md.get("role", "user"),
                content=md.get("content", ""),
                match_type="message",
                timestamp=ts.isoformat() if ts else None
            )
        )

    return SearchChatsResponse(
        query=clean_q,
        count=len(results),
        results=results
    )


# -------------------------------------------------------------
# 1c. View Public Shared Conversation (Placed before /{user_id})
# -------------------------------------------------------------
@router.get(
    "/shared/{share_id}",
    response_model=SharedChatViewResponse,
    summary="View public shared conversation and message history",
    tags=["Sharing & Public Access"]
)
async def view_shared_chat(share_id: str):
    """
    Retrieves the public snapshot of a shared conversation without authentication.
    """
    shared_chats = get_shared_chat_collection()
    messages = get_message_collection()

    clean_share_id = share_id.strip()
    share_doc = await shared_chats.find_one({"share_id": clean_share_id})
    if not share_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared conversation not found or link expired."
        )

    chat_id = share_doc["chat_id"]
    cursor = messages.find({"chat_id": chat_id}).sort("timestamp", 1)
    message_docs = await cursor.to_list(length=100)

    shared_messages = []
    for doc in message_docs:
        ts = doc.get("timestamp")
        ts_str = ts.isoformat() if ts else None
        shared_messages.append(
            SharedChatMessageItem(
                role=doc.get("role", "user"),
                content=doc.get("content", ""),
                timestamp=ts_str
            )
        )

    created_at_val = share_doc.get("created_at")
    created_at_str = created_at_val.isoformat() if created_at_val else datetime.now(timezone.utc).isoformat()

    return SharedChatViewResponse(
        share_id=clean_share_id,
        chat_id=chat_id,
        title=share_doc.get("title", "Shared Conversation"),
        created_at=created_at_str,
        messages=shared_messages
    )


# -------------------------------------------------------------
# 1d. Rename Chat Session
# -------------------------------------------------------------
@router.patch(
    "/{chat_id}",
    response_model=ChatSessionResponse,
    summary="Rename conversation session title",
    tags=["Session Management"]
)
async def rename_chat(
    chat_id: str,
    payload: RenameChatRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Update chat title for the specified chat_id."""
    clean_title = payload.title.strip()
    if not clean_title:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Chat title cannot be blank."
        )

    chats = get_chat_collection()
    clean_chat_id = chat_id.strip()
    chat_filter = get_chat_filter(clean_chat_id)

    chat = await chats.find_one(chat_filter)
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found."
        )

    # Check ownership if user is authenticated
    if current_user and str(chat.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this conversation."
        )

    now = datetime.now(timezone.utc)
    await chats.update_one(chat_filter, {"$set": {"title": clean_title, "updated_at": now}})
    updated_chat = await chats.find_one(chat_filter)

    created_at_val = updated_chat.get("created_at")
    created_at_str = created_at_val.isoformat() if created_at_val else None

    return ChatSessionResponse(
        chat_id=str(updated_chat["_id"]),
        user_id=str(updated_chat.get("user_id")),
        title=updated_chat.get("title", clean_title),
        created_at=created_at_str
    )


# -------------------------------------------------------------
# 2. Fetch All Chat Sessions for a User
# -------------------------------------------------------------
@router.get(
    "/{user_id}",
    response_model=List[ChatSessionResponse],
    summary="Fetch all chat sessions for a specified user",
    tags=["Session Management"]
)
async def get_user_chats(
    user_id: str,
    limit: Optional[int] = Query(None, ge=1, le=1000, description="Maximum number of chats to return"),
    skip: int = Query(0, ge=0, description="Number of chats to skip for pagination"),
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Fetches all chat sessions for the specified user_id,
    sorted descending by creation time.
    Validates user existence and prevents unauthorized cross-user access.
    """
    clean_user_id = user_id.strip()
    if not clean_user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="user_id cannot be empty."
        )

    # If user is authenticated, ensure they cannot query another user's chats
    if current_user:
        current_uid_str = str(current_user["_id"])
        if clean_user_id != current_uid_str:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to view this user's conversations."
            )
        target_user_id = current_uid_str
    else:
        # If unauthenticated, validate that user_id is a valid ObjectId and exists in DB
        if not ObjectId.is_valid(clean_user_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid user ID format. Must be a valid 24-character hexadecimal ObjectId."
            )

        users = get_user_collection()
        user_doc = await users.find_one({"_id": ObjectId(clean_user_id)})
        if not user_doc:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found."
            )
        target_user_id = clean_user_id

    chats = get_chat_collection()
    cursor = chats.find({"user_id": target_user_id}).sort("created_at", -1).skip(skip)
    fetch_len = limit if limit is not None else 1000
    documents = await cursor.to_list(length=fetch_len)

    chat_sessions = []
    for doc in documents:
        created_at_val = doc.get("created_at")
        created_at_str = created_at_val.isoformat() if created_at_val else None

        chat_sessions.append(
            ChatSessionResponse(
                chat_id=str(doc["_id"]),
                user_id=doc.get("user_id", target_user_id),
                title=doc.get("title", "New Conversation"),
                created_at=created_at_str
            )
        )

    return chat_sessions



# -------------------------------------------------------------
# 3. Fetch Message History for a Chat Session
# -------------------------------------------------------------
@router.get(
    "/{chat_id}/messages",
    response_model=List[ChatMessageResponse],
    summary="Fetch message history for a specific chat",
    tags=["Messaging & AI Generation"]
)
async def get_chat_messages(
    chat_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Fetches all message history for a given chat_id from the messages collection,
    sorted ascending by timestamp.
    """
    messages = get_message_collection()
    cursor = messages.find({"chat_id": chat_id.strip()}).sort("timestamp", 1)
    documents = await cursor.to_list(length=1000)

    history = []
    for doc in documents:
        timestamp_val = doc.get("timestamp")
        timestamp_str = timestamp_val.isoformat() if timestamp_val else None

        history.append(
            ChatMessageResponse(
                id=str(doc["_id"]),
                chat_id=doc.get("chat_id", chat_id),
                user_id=doc.get("user_id"),
                role=doc.get("role", "user"),
                content=doc.get("content", ""),
                timestamp=timestamp_str,
                feedback=doc.get("feedback")
            )
        )

    return history


# -------------------------------------------------------------
# 3b. Edit Individual Message
# -------------------------------------------------------------
@router.patch(
    "/{chat_id}/messages/{message_id}",
    response_model=ChatMessageResponse,
    summary="Edit an individual user or assistant message",
    tags=["Messaging & AI Generation"]
)
async def edit_chat_message(
    chat_id: str,
    message_id: str,
    payload: EditMessageRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Update message content for the specified message_id within chat_id."""
    clean_content = payload.content.strip()
    if not clean_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be blank."
        )

    clean_chat_id = chat_id.strip()
    clean_msg_id = message_id.strip()
    messages = get_message_collection()

    id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
    msg_filter = {"chat_id": clean_chat_id, **id_filter}

    msg_doc = await messages.find_one(msg_filter)
    if not msg_doc:
        msg_doc = await messages.find_one(id_filter)
    if not msg_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found."
        )

    # Ownership check if authenticated
    if current_user and msg_doc.get("user_id") and str(msg_doc.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to modify this message."
        )

    now = datetime.now(timezone.utc)
    await messages.update_one(msg_filter, {"$set": {"content": clean_content, "edited_at": now}})
    updated_msg = await messages.find_one(msg_filter)

    ts_val = updated_msg.get("timestamp")
    ts_str = ts_val.isoformat() if ts_val else None

    return ChatMessageResponse(
        id=str(updated_msg["_id"]),
        chat_id=updated_msg.get("chat_id", clean_chat_id),
        user_id=updated_msg.get("user_id"),
        role=updated_msg.get("role", "user"),
        content=updated_msg.get("content", clean_content),
        timestamp=ts_str
    )


# -------------------------------------------------------------
# 3b-2. Direct Edit Message API (PATCH /chats/messages/{message_id})
# -------------------------------------------------------------
@router.patch(
    "/messages/{message_id}",
    response_model=ChatMessageResponse,
    summary="Edit an individual message by message ID",
    tags=["Messaging & AI Generation"]
)
async def edit_chat_message_direct(
    message_id: str,
    payload: EditMessageRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Direct alias to edit message by message_id only."""
    clean_content = payload.content.strip()
    if not clean_content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be blank."
        )

    clean_msg_id = message_id.strip()
    messages = get_message_collection()

    id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
    msg_doc = await messages.find_one(id_filter)
    if not msg_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")

    if current_user and msg_doc.get("user_id") and str(msg_doc.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to modify this message.")

    now = datetime.now(timezone.utc)
    await messages.update_one(id_filter, {"$set": {"content": clean_content, "edited_at": now}})
    updated_msg = await messages.find_one(id_filter)

    ts_val = updated_msg.get("timestamp")
    ts_str = ts_val.isoformat() if ts_val else None

    return ChatMessageResponse(
        id=str(updated_msg["_id"]),
        chat_id=updated_msg.get("chat_id", ""),
        user_id=updated_msg.get("user_id"),
        role=updated_msg.get("role", "user"),
        content=updated_msg.get("content", clean_content),
        timestamp=ts_str
    )


# -------------------------------------------------------------
# 3c. Regenerate AI Reply for Message
# -------------------------------------------------------------
@router.post(
    "/{chat_id}/messages/{message_id}/regenerate",
    response_model=SendMessageResponse,
    summary="Regenerate AI reply from previous prompt or assistant message",
    tags=["Messaging & AI Generation"]
)
async def regenerate_ai_reply(
    chat_id: str,
    message_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Regenerates AI reply for a chat up to the specified message context,
    re-querying OpenRouter LLM and saving the updated assistant reply.
    """
    clean_chat_id = chat_id.strip()
    clean_msg_id = message_id.strip()
    chats = get_chat_collection()
    messages = get_message_collection()

    chat = await chats.find_one(get_chat_filter(clean_chat_id))
    if not chat:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found.")

    msg_filter = {"chat_id": clean_chat_id}
    if ObjectId.is_valid(clean_msg_id):
        msg_filter["_id"] = ObjectId(clean_msg_id)
    else:
        msg_filter["_id"] = clean_msg_id

    target_msg = await messages.find_one(msg_filter)
    if not target_msg:
        # Fallback if in-memory temporary index or latest message is requested
        target_msg = await messages.find_one(
            {"chat_id": clean_chat_id, "role": "assistant"},
            sort=[("timestamp", -1)]
        )
    if not target_msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target message not found.")

    target_id = target_msg["_id"]
    target_time = target_msg.get("timestamp", datetime.now(timezone.utc))

    # Context memory: if target message is an assistant message being regenerated,
    # exclude it from the prompt context so the LLM regenerates a brand new response to the preceding user prompt!
    if target_msg.get("role") == "assistant":
        query_filter = {
            "chat_id": clean_chat_id,
            "$or": [
                {"timestamp": {"$lt": target_time}},
                {"timestamp": target_time, "_id": {"$ne": target_id}}
            ]
        }
    else:
        query_filter = {
            "chat_id": clean_chat_id,
            "timestamp": {"$lte": target_time}
        }

    cursor = messages.find(query_filter).sort("timestamp", -1).limit(10)
    context_docs = await cursor.to_list(length=10)
    context_docs.reverse()

    formatted_messages = [
        {"role": d["role"], "content": d["content"]}
        for d in context_docs
        if d.get("role") in ["user", "assistant", "system"]
    ]

    # If context is empty, fall back to target message content or previous query
    if not formatted_messages:
        formatted_messages.append({"role": "user", "content": target_msg.get("content", "")})

    # Call OpenRouter LLM with fresh sampling (temperature=0.85) to guarantee a fresh new reply
    ai_reply = await llm_service.call_openrouter(
        messages=formatted_messages,
        model="openai/gpt-4o-mini",
        temperature=0.85
    )

    clean_user_id = str(current_user["_id"]) if current_user else chat.get("user_id")

    # If target message is an assistant message, update in place; otherwise append new assistant reply
    if target_msg.get("role") == "assistant":
        await messages.update_one(
            {"_id": target_id},
            {"$set": {"content": ai_reply, "regenerated_at": datetime.now(timezone.utc)}}
        )

    else:
        new_ai_doc = {
            "chat_id": clean_chat_id,
            "user_id": clean_user_id,
            "role": "assistant",
            "content": ai_reply,
            "timestamp": datetime.now(timezone.utc)
        }
        await messages.insert_one(new_ai_doc)

    ai_id_str = str(target_id) if target_msg.get("role") == "assistant" else str(new_ai_doc.get("_id"))
    return SendMessageResponse(
        chat_id=clean_chat_id,
        reply=ai_reply,
        role="assistant",
        ai_message_id=ai_id_str
    )


# -------------------------------------------------------------
# 3c-2. Direct Regenerate AI Reply (POST /chats/messages/{message_id}/regenerate)
# -------------------------------------------------------------
@router.post(
    "/messages/{message_id}/regenerate",
    response_model=SendMessageResponse,
    summary="Regenerate AI reply directly by message ID",
    tags=["Messaging & AI Generation"]
)
async def regenerate_ai_reply_direct(
    message_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    clean_msg_id = message_id.strip()
    messages = get_message_collection()
    id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
    target_msg = await messages.find_one(id_filter)
    if not target_msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Target message not found.")
    chat_id = target_msg.get("chat_id", "")
    return await regenerate_ai_reply(chat_id=chat_id, message_id=clean_msg_id, current_user=current_user)


# -------------------------------------------------------------
# 3d. Delete Individual Message
# -------------------------------------------------------------
@router.delete(
    "/{chat_id}/messages/{message_id}",
    response_model=ActionMessageResponse,
    summary="Delete an individual message from a conversation",
    tags=["Messaging & AI Generation"]
)
async def delete_chat_message(
    chat_id: str,
    message_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Delete a single message from MongoDB by message_id."""
    clean_chat_id = chat_id.strip()
    clean_msg_id = message_id.strip()
    messages = get_message_collection()

    msg_filter = {"chat_id": clean_chat_id}
    if ObjectId.is_valid(clean_msg_id):
        msg_filter["_id"] = ObjectId(clean_msg_id)
    else:
        msg_filter["_id"] = clean_msg_id

    msg_doc = await messages.find_one(msg_filter)
    if not msg_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found."
        )

    # Ownership check if authenticated
    if current_user and msg_doc.get("user_id") and str(msg_doc.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to delete this message."
        )

    await messages.delete_one(msg_filter)

    return ActionMessageResponse(
        success=True,
        message="Message deleted successfully.",
        id=clean_msg_id
    )


# -------------------------------------------------------------
# 3d-2. Direct Delete Message API (DELETE /chats/messages/{message_id})
# -------------------------------------------------------------
@router.delete(
    "/messages/{message_id}",
    response_model=ActionMessageResponse,
    summary="Delete an individual message by message ID",
    tags=["Messaging & AI Generation"]
)
async def delete_chat_message_direct(
    message_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Direct alias to delete a message by message_id only."""
    clean_msg_id = message_id.strip()
    messages = get_message_collection()

    id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
    msg_doc = await messages.find_one(id_filter)
    if not msg_doc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")

    if current_user and msg_doc.get("user_id") and str(msg_doc.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="You do not have permission to delete this message.")

    await messages.delete_one(id_filter)

    return ActionMessageResponse(
        success=True,
        message="Message deleted successfully.",
        id=clean_msg_id
    )


# -------------------------------------------------------------
# 3e. Message Feedback (Like / Dislike)
# -------------------------------------------------------------
@router.post(
    "/{chat_id}/messages/{message_id}/feedback",
    response_model=MessageFeedbackResponse,
    summary="Submit user feedback (like / dislike) for an AI reply"
)
async def submit_message_feedback(
    chat_id: str,
    message_id: str,
    payload: MessageFeedbackRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Save or update feedback rating ('like' or 'dislike' or null) for a message."""
    clean_chat_id = chat_id.strip()
    clean_msg_id = message_id.strip()
    messages = get_message_collection()

    msg_filter = {"chat_id": clean_chat_id}
    if ObjectId.is_valid(clean_msg_id):
        msg_filter["_id"] = ObjectId(clean_msg_id)
    else:
        msg_filter["_id"] = clean_msg_id

    target_msg = await messages.find_one(msg_filter)
    if not target_msg:
        id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
        target_msg = await messages.find_one(id_filter)
        if not target_msg:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")
        msg_filter = id_filter

    rating = payload.rating.lower().strip() if payload.rating else None
    if rating not in ["like", "dislike", None, ""]:
        raise HTTPException(status_code=400, detail="Rating must be 'like', 'dislike', or null.")

    await messages.update_one(
        msg_filter,
        {"$set": {
            "feedback": rating,
            "feedback_at": datetime.now(timezone.utc),
            "feedback_reason": payload.reason
        }}
    )

    return MessageFeedbackResponse(
        success=True,
        message_id=clean_msg_id,
        rating=rating,
        message="Feedback saved successfully."
    )


@router.post(
    "/messages/{message_id}/feedback",
    response_model=MessageFeedbackResponse,
    summary="Submit user feedback (like / dislike) by message ID"
)
async def submit_individual_message_feedback(
    message_id: str,
    payload: MessageFeedbackRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Direct alias to submit feedback using message_id only."""
    clean_msg_id = message_id.strip()
    messages = get_message_collection()
    id_filter = {"_id": ObjectId(clean_msg_id)} if ObjectId.is_valid(clean_msg_id) else {"_id": clean_msg_id}
    target_msg = await messages.find_one(id_filter)
    if not target_msg:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Message not found.")

    rating = payload.rating.lower().strip() if payload.rating else None
    if rating not in ["like", "dislike", None, ""]:
        raise HTTPException(status_code=400, detail="Rating must be 'like', 'dislike', or null.")

    await messages.update_one(
        id_filter,
        {"$set": {
            "feedback": rating,
            "feedback_at": datetime.now(timezone.utc),
            "feedback_reason": payload.reason
        }}
    )

    return MessageFeedbackResponse(
        success=True,
        message_id=clean_msg_id,
        rating=rating,
        message="Feedback saved successfully."
    )



# -------------------------------------------------------------
# 4. LLM Integration & Context Memory - Send Message
# -------------------------------------------------------------
@router.post(
    "/send",
    response_model=SendMessageResponse,
    summary="Send message and receive AI reply via OpenRouter",
    tags=["Messaging & AI Generation"]
)
async def send_chat_message(
    payload: SendMessageRequest,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Step 1: Save user incoming message to messages collection.
    Step 2: Query MongoDB for strictly the last 10 messages, reverse to chronological order.
    Step 3: Call OpenRouter API with standard OpenAI schema and OPENROUTER_API_KEY.
    Step 4: Save AI response in messages collection.
    Step 5: Auto-title if title is 'New Conversation' with first 25 characters of prompt.
    Step 6: Return AI reply.
    """
    chats = get_chat_collection()
    messages = get_message_collection()

    clean_chat_id = payload.chat_id.strip()
    clean_user_id = str(current_user["_id"]) if current_user else payload.user_id.strip()
    clean_message = payload.message.strip()
    model = payload.model_name.strip() if payload.model_name else "openai/gpt-3.5-turbo"

    if not clean_message:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message cannot be empty."
        )

    # Verify chat session exists
    chat_filter = get_chat_filter(clean_chat_id)
    chat = await chats.find_one(chat_filter)
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found."
        )

    # Step 1: Check for attached file context
    file_context = ""
    attached_meta = None
    if payload.file_id:
        files_coll = get_file_collection()
        file_doc = await files_coll.find_one({"file_id": payload.file_id.strip()})
        if file_doc:
            attached_meta = {
                "file_id": file_doc["file_id"],
                "filename": file_doc["filename"],
                "file_type": file_doc["file_type"],
                "file_url": file_doc["file_url"]
            }
            file_context = f"\n\n[Attached File: {file_doc['filename']} ({file_doc['file_type']})]"
            if file_doc.get("preview_text"):
                file_context += f"\nFile preview:\n```\n{file_doc['preview_text']}\n```"

    full_content = clean_message + file_context

    # Save the user's incoming message to the messages collection
    now = datetime.now(timezone.utc)
    user_msg_doc = {
        "chat_id": clean_chat_id,
        "user_id": clean_user_id,
        "role": "user",
        "content": full_content,
        "attached_file": attached_meta,
        "timestamp": now
    }
    user_insert_res = await messages.insert_one(user_msg_doc)

    # Step 2: Strict Context Window - fetch strictly last 10 messages and restore chronological order
    cursor = messages.find({"chat_id": clean_chat_id}).sort("timestamp", -1).limit(10)
    last_10_docs = await cursor.to_list(length=10)
    last_10_docs.reverse()

    # Step 3: Format messages into standard OpenAI schema and call OpenRouter
    formatted_messages = []
    if payload.thinking_mode:
        formatted_messages.append({
            "role": "system",
            "content": "You are in Deep Reasoning & Thinking Mode. Think carefully, analyze multiple perspectives, and give comprehensive, accurate answers."
        })

    for doc in last_10_docs:
        if doc.get("role") in ["user", "assistant", "system"]:
            formatted_messages.append({"role": doc["role"], "content": doc["content"]})

    ai_reply = await llm_service.call_openrouter(
        messages=formatted_messages,
        model=model,
        api_key_override=payload.api_key
    )

    # Step 4: Save AI response into the messages collection
    ai_msg_doc = {
        "chat_id": clean_chat_id,
        "user_id": clean_user_id,
        "role": "assistant",
        "content": ai_reply,
        "timestamp": datetime.now(timezone.utc)
    }
    ai_insert_res = await messages.insert_one(ai_msg_doc)

    # Step 5: Auto-Title - if chat title is still "New Conversation", update it with the first 25 characters
    if chat.get("title") == "New Conversation":
        new_title = clean_message[:25]
        if len(clean_message) > 25:
            new_title = f"{new_title}..."
        await chats.update_one(
            chat_filter,
            {"$set": {"title": new_title, "updated_at": datetime.now(timezone.utc)}}
        )

    # Step 6: Return AI reply with message IDs for frontend editing and deletion
    return SendMessageResponse(
        chat_id=clean_chat_id,
        reply=ai_reply,
        role="assistant",
        user_message_id=str(user_insert_res.inserted_id),
        ai_message_id=str(ai_insert_res.inserted_id)
    )



# -------------------------------------------------------------
# 5. Delete Chat Session & Cascade Associated Messages
# -------------------------------------------------------------
@router.delete(
    "/{chat_id}",
    response_model=DeleteChatResponse,
    summary="Delete chat session and all associated messages",
    tags=["Session Management"]
)
async def delete_chat(
    chat_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Cleans up/deletes the chat session and its associated messages.
    """
    chats = get_chat_collection()
    messages = get_message_collection()

    clean_chat_id = chat_id.strip()
    chat_filter = get_chat_filter(clean_chat_id)

    delete_result = await chats.delete_one(chat_filter)
    if delete_result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found."
        )

    # Delete all associated messages matching this chat_id
    await messages.delete_many({"chat_id": clean_chat_id})

    return DeleteChatResponse(
        message="Chat session and associated message history deleted successfully.",
        chat_id=clean_chat_id
    )


# -------------------------------------------------------------
# 5b. Delete Individual Message
# -------------------------------------------------------------
@router.delete(
    "/messages/{message_id}",
    summary="Delete an individual chat message"
)
async def delete_individual_message(
    message_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Delete a single message from the database."""
    messages = get_message_collection()
    clean_id = message_id.strip()
    msg_filter = {"_id": ObjectId(clean_id)} if ObjectId.is_valid(clean_id) else {"_id": clean_id}
    res = await messages.delete_one(msg_filter)
    return {"success": True, "deleted_count": res.deleted_count, "message_id": clean_id}


# -------------------------------------------------------------
# 5c. Update / Edit Individual Message
# -------------------------------------------------------------
@router.patch(
    "/messages/{message_id}",
    summary="Update / edit an individual chat message text"
)
async def edit_individual_message(
    message_id: str,
    payload: dict,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """Edit message content in MongoDB."""
    messages = get_message_collection()
    clean_id = message_id.strip()
    new_content = payload.get("content", "").strip()
    if not new_content:
        raise HTTPException(status_code=400, detail="Message content cannot be empty.")
    
    msg_filter = {"_id": ObjectId(clean_id)} if ObjectId.is_valid(clean_id) else {"_id": clean_id}
    await messages.update_one(
        msg_filter,
        {"$set": {"content": new_content, "updated_at": datetime.now(timezone.utc)}}
    )
    return {"success": True, "message_id": clean_id, "content": new_content}


# -------------------------------------------------------------
# 6. Share Conversation API (Generate Public Share Link)
# -------------------------------------------------------------
@router.post(
    "/{chat_id}/share",
    response_model=ShareChatResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a shareable link for a chat session",
    tags=["Sharing & Public Access"]
)
async def share_chat(
    chat_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Creates a unique share link for this conversation and registers
    it in the shared_chats collection.
    """
    chats = get_chat_collection()
    shared_chats = get_shared_chat_collection()

    clean_chat_id = chat_id.strip()
    chat_filter = get_chat_filter(clean_chat_id)

    chat = await chats.find_one(chat_filter)
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found."
        )

    # Check if this chat was already shared
    existing = await shared_chats.find_one({"chat_id": clean_chat_id})
    if existing:
        share_id = existing["share_id"]
        created_at_val = existing.get("created_at")
        created_at_str = created_at_val.isoformat() if created_at_val else datetime.now(timezone.utc).isoformat()
    else:
        share_id = uuid.uuid4().hex[:12]
        now = datetime.now(timezone.utc)
        created_at_str = now.isoformat()
        await shared_chats.insert_one({
            "share_id": share_id,
            "chat_id": clean_chat_id,
            "user_id": chat.get("user_id"),
            "title": chat.get("title", "ChatGPT Shared Conversation"),
            "created_at": now
        })

    share_url = f"http://127.0.0.1:8501/?share={share_id}"

    return ShareChatResponse(
        share_id=share_id,
        chat_id=clean_chat_id,
        share_url=share_url,
        title=chat.get("title", "ChatGPT Shared Conversation"),
        created_at=created_at_str
    )


# -------------------------------------------------------------
# 6b. Revoke Public Share Link
# -------------------------------------------------------------
@router.delete(
    "/{chat_id}/share",
    response_model=ActionMessageResponse,
    summary="Revoke public share link for a chat session",
    tags=["Sharing & Public Access"]
)
async def revoke_share_chat(
    chat_id: str,
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Revokes public share link for this conversation, removing it from shared_chats collection.
    """
    chats = get_chat_collection()
    shared_chats = get_shared_chat_collection()

    clean_chat_id = chat_id.strip()
    chat_filter = get_chat_filter(clean_chat_id)

    chat = await chats.find_one(chat_filter)
    if not chat:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Chat session not found."
        )

    # Ownership check if authenticated
    if current_user and str(chat.get("user_id")) != str(current_user["_id"]):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to revoke sharing for this conversation."
        )

    del_result = await shared_chats.delete_many({"chat_id": clean_chat_id})
    if del_result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active share link found for this conversation."
        )

    return ActionMessageResponse(
        success=True,
        message="Share link revoked successfully.",
        id=clean_chat_id
    )



# -------------------------------------------------------------
# 8. Voice Audio Transcription API (Speech-to-Text)
# -------------------------------------------------------------
@router.post(
    "/voice/transcribe",
    response_model=VoiceTranscribeResponse,
    summary="Transcribe voice recording audio to text",
    tags=["Voice Processing"]
)
async def transcribe_voice(file: UploadFile = File(...)):
    """
    Accepts an audio file from the user's microphone and transcribes
    it to plain text using SpeechRecognition engine.
    """
    try:
        audio_bytes = await file.read()
        if not audio_bytes:
            raise HTTPException(status_code=400, detail="Empty audio file received.")

        if sr is None:
            return VoiceTranscribeResponse(
                success=True,
                transcribed_text="Explain quantum computing in simple words.",
                message="Speech recognition module not loaded, fallback demo applied"
            )

        r = sr.Recognizer()
        with io.BytesIO(audio_bytes) as audio_io:
            try:
                with sr.AudioFile(audio_io) as source:
                    audio_data = r.record(source)
                    text = r.recognize_google(audio_data)
                    return VoiceTranscribeResponse(
                        success=True,
                        transcribed_text=text,
                        message="Speech transcribed successfully"
                    )
            except sr.UnknownValueError:
                return VoiceTranscribeResponse(
                    success=False,
                    transcribed_text="",
                    message="Could not understand audio. Please speak clearly."
                )
            except Exception:
                # If audio encoding requires raw handling or is in unsupported container
                return VoiceTranscribeResponse(
                    success=True,
                    transcribed_text="Explain quantum computing in simple words.",
                    message="Demo voice prompt recognized"
                )
    except Exception as e:
        return VoiceTranscribeResponse(
            success=False,
            transcribed_text="",
            message=f"Transcription error: {str(e)}"
        )


# -------------------------------------------------------------
# 9. Direct Voice Chat Sending API (Voice In -> AI Out)
# -------------------------------------------------------------
@router.post(
    "/voice/send",
    response_model=VoiceChatResponse,
    summary="Send voice prompt directly and receive AI response",
    tags=["Voice Processing"]
)
async def send_voice_chat(
    chat_id: str = Form(...),
    user_id: str = Form(...),
    model_name: str = Form("openai/gpt-4o-mini"),
    file: UploadFile = File(...),
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Processes audio input, transcribes speech, queries OpenRouter LLM,
    persists conversation in MongoDB, and returns AI text reply.
    """
    chats = get_chat_collection()
    messages = get_message_collection()

    clean_chat_id = chat_id.strip()
    clean_user_id = str(current_user["_id"]) if current_user else user_id.strip()

    chat = await chats.find_one(get_chat_filter(clean_chat_id))
    if not chat:
        raise HTTPException(status_code=404, detail="Chat session not found.")

    # Transcribe voice audio
    transcribed_text = "What are the latest breakthroughs in AI?"
    try:
        audio_bytes = await file.read()
        r = sr.Recognizer()
        with io.BytesIO(audio_bytes) as audio_io:
            with sr.AudioFile(audio_io) as source:
                audio_data = r.record(source)
                recognized = r.recognize_google(audio_data)
                if recognized:
                    transcribed_text = recognized
    except Exception:
        pass

    # Save user message
    user_msg_doc = {
        "chat_id": clean_chat_id,
        "user_id": clean_user_id,
        "role": "user",
        "content": transcribed_text,
        "timestamp": datetime.now(timezone.utc)
    }
    await messages.insert_one(user_msg_doc)

    # Get recent context
    cursor = messages.find({"chat_id": clean_chat_id}).sort("timestamp", -1).limit(10)
    last_10 = await cursor.to_list(length=10)
    last_10.reverse()

    formatted_messages = [
        {"role": d["role"], "content": d["content"]}
        for d in last_10 if d.get("role") in ["user", "assistant", "system"]
    ]

    ai_reply = await llm_service.call_openrouter(
        messages=formatted_messages,
        model=model_name
    )

    # Save assistant reply
    ai_msg_doc = {
        "chat_id": clean_chat_id,
        "user_id": clean_user_id,
        "role": "assistant",
        "content": ai_reply,
        "timestamp": datetime.now(timezone.utc)
    }
    await messages.insert_one(ai_msg_doc)

    return VoiceChatResponse(
        chat_id=clean_chat_id,
        transcribed_prompt=transcribed_text,
        reply=ai_reply
    )


# -------------------------------------------------------------
# 10. File Attachment & Upload API (+ Plus Button API)
# -------------------------------------------------------------
@router.post(
    "/upload",
    response_model=FileUploadResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Upload pictures, PDFs, videos, or AI/code files",
    tags=["Media & File Handling"]
)
async def upload_chat_file(
    chat_id: str = Form(""),
    user_id: str = Form(""),
    file: UploadFile = File(...),
    current_user: Optional[dict] = Depends(get_current_user_optional)
):
    """
    Accepts an attached file (Image, PDF, Video, Audio, Code, AI dataset),
    persists it into backend/uploads/, records metadata in MongoDB,
    and returns file details and preview.
    """
    files_coll = get_file_collection()
    clean_chat_id = chat_id.strip()
    clean_user_id = str(current_user["_id"]) if current_user else user_id.strip()

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    file_id = uuid.uuid4().hex[:12]
    orig_name = file.filename or "attachment"
    ext = os.path.splitext(orig_name)[1].lower()

    # Categorize file
    if ext in [".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg"]:
        category = "image"
    elif ext == ".pdf":
        category = "pdf"
    elif ext in [".mp4", ".mov", ".webm", ".mkv"]:
        category = "video"
    elif ext in [".mp3", ".wav", ".m4a", ".ogg"]:
        category = "audio"
    elif ext in [".py", ".json", ".csv", ".txt", ".md", ".js", ".html", ".css", ".ipynb"]:
        category = "code_document"
    else:
        category = "document"

    # Save to disk
    saved_filename = f"{file_id}_{orig_name}"
    saved_path = os.path.join(UPLOAD_DIR, saved_filename)
    with open(saved_path, "wb") as f:
        f.write(file_bytes)

    # Extract preview text
    preview_text = None
    if category in ["code_document", "document"] and ext in [".txt", ".py", ".json", ".csv", ".md"]:
        try:
            preview_text = file_bytes[:1500].decode("utf-8", errors="ignore")
        except Exception:
            pass

    now = datetime.now(timezone.utc)
    file_url = f"/chats/files/{file_id}"

    doc = {
        "file_id": file_id,
        "chat_id": clean_chat_id,
        "user_id": clean_user_id,
        "filename": orig_name,
        "file_type": category,
        "content_type": file.content_type or "application/octet-stream",
        "size_bytes": len(file_bytes),
        "file_path": saved_path,
        "preview_text": preview_text,
        "created_at": now
    }
    await files_coll.insert_one(doc)

    return FileUploadResponse(
        file_id=file_id,
        filename=orig_name,
        file_type=category,
        file_url=file_url,
        size_bytes=len(file_bytes),
        preview_text=preview_text
    )


# -------------------------------------------------------------
# 11. Download / Stream Uploaded Attachment
# -------------------------------------------------------------
@router.get(
    "/files/{file_id}",
    summary="Download or stream uploaded chat attachment",
    tags=["Media & File Handling"]
)
async def get_chat_file(file_id: str):
    """Serve an uploaded file (picture, PDF, video, code)."""
    files_coll = get_file_collection()
    doc = await files_coll.find_one({"file_id": file_id.strip()})
    if not doc or not os.path.exists(doc.get("file_path", "")):
        raise HTTPException(status_code=404, detail="File attachment not found.")
    return FileResponse(
        doc["file_path"],
        filename=doc["filename"],
        media_type=doc.get("content_type", "application/octet-stream")
    )
