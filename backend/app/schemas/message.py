from pydantic import BaseModel
from datetime import datetime


class MessageCreate(BaseModel):
    """Message creation schema."""
    recipient_id: int
    message_text: str


class MessageResponse(BaseModel):
    """Message response schema."""
    id: int
    sender_id: int
    recipient_id: int
    message_text: str
    is_read: bool
    created_at: datetime
    
    class Config:
        from_attributes = True
