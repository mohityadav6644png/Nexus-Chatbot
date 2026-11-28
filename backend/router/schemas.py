from typing import Optional
from pydantic import BaseModel, Field


class CreateChatRequest(BaseModel):
    user_id: str = Field(..., description="Unique ID of the user creating the conversation")


class CreateChatResponse(BaseModel):
    chat_id: str
    title: str
    created_at: Optional[str] = None


class ChatSessionResponse(BaseModel):
    chat_id: str
    user_id: str
    title: str
    created_at: Optional[str] = None


class ChatMessageResponse(BaseModel):
    id: str
    chat_id: str
    user_id: Optional[str] = None
    role: str
    content: str
    timestamp: Optional[str] = None
    feedback: Optional[str] = None


class SendMessageRequest(BaseModel):
    chat_id: str = Field(..., description="The chat session ID")
    user_id: str = Field(..., description="User ID sending the prompt")
    message: str = Field(..., description="User message text")
    model_name: Optional[str] = Field("openai/gpt-4o-mini", description="OpenRouter model (default: openai/gpt-4o-mini)")
    api_key: Optional[str] = Field(None, description="Optional OpenRouter API key override (defaults to OPENROUTER_API_KEY from .env)")
    file_id: Optional[str] = Field(None, description="Optional attached file ID")
    file_url: Optional[str] = Field(None, description="Optional attached file URL")
    thinking_mode: Optional[bool] = Field(False, description="Enable Think / Reasoning Mode")


class SendMessageResponse(BaseModel):
    chat_id: str
    reply: str
    role: str = "assistant"
    thinking_content: Optional[str] = None
    user_message_id: Optional[str] = None
    ai_message_id: Optional[str] = None



class FileUploadResponse(BaseModel):
    file_id: str
    filename: str
    file_type: str
    file_url: str
    size_bytes: int
    preview_text: Optional[str] = None


class DeleteChatResponse(BaseModel):
    message: str
    chat_id: str


# -------------------------------------------------------------
# Share Chat Schemas
# -------------------------------------------------------------
class ShareChatResponse(BaseModel):
    share_id: str
    chat_id: str
    share_url: str
    title: str
    created_at: str


class SharedChatMessageItem(BaseModel):
    role: str
    content: str
    timestamp: Optional[str] = None


class SharedChatViewResponse(BaseModel):
    share_id: str
    chat_id: str
    title: str
    created_at: str
    messages: list[SharedChatMessageItem]


# -------------------------------------------------------------
# Voice / Mic Schemas
# -------------------------------------------------------------
class VoiceTranscribeResponse(BaseModel):
    success: bool
    transcribed_text: str
    message: Optional[str] = None


class VoiceChatResponse(BaseModel):
    chat_id: str
    transcribed_prompt: str
    reply: str
    role: str = "assistant"


# -------------------------------------------------------------
# New Chat Operation Schemas
# -------------------------------------------------------------
class RenameChatRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=100, description="New title for the chat")


class EditMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, description="Updated message content")


class ActionMessageResponse(BaseModel):
    success: bool = True
    message: str
    id: Optional[str] = None


class SearchResultItem(BaseModel):
    chat_id: str
    title: str
    message_id: Optional[str] = None
    role: Optional[str] = None
    content: Optional[str] = None
    match_type: str = "title"  # "title" or "message"
    timestamp: Optional[str] = None


class SearchChatsResponse(BaseModel):
    query: str
    count: int
    results: list[SearchResultItem]


# -------------------------------------------------------------
# Message Feedback (Like / Dislike) Schemas
# -------------------------------------------------------------
class MessageFeedbackRequest(BaseModel):
    rating: Optional[str] = Field(None, description="Rating: 'like', 'dislike', or null to clear")
    reason: Optional[str] = Field(None, description="Optional feedback explanation")


class MessageFeedbackResponse(BaseModel):
    success: bool = True
    message_id: str
    rating: Optional[str] = None
    message: str = "Feedback updated successfully"

# -------------------------------------------------------------
# Draft Schemas
# -------------------------------------------------------------
class SaveDraftRequest(BaseModel):
    draft_text: str = Field(default="", description="Draft message text")


class DraftResponse(BaseModel):
    user_id: str
    chat_id: str
    draft_text: str
    updated_at: Optional[str] = None


class DeleteDraftResponse(BaseModel):
    success: bool = True
    message: str = "Draft deleted successfully."
    chat_id: str
