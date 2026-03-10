from pydantic import BaseModel, Field
from typing import Optional

# ── Inbound ───────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message:       str            = Field(..., min_length=1, max_length=500,
                                          example="I want something spicy")
    restaurant_id: str            = Field(default="rest_123",
                                          example="rest_123")
    session_id:    Optional[str]  = Field(default=None,
                                          example="user_abc_001")

# ── Outbound ──────────────────────────────────────────────────────────────────
class RecommendedItem(BaseModel):
    id:        Optional[str]
    name:      str
    price:     float
    image_url: Optional[str] = ""

class ChatResponse(BaseModel):
    session_id:        str
    response_text:     str
    recommended_items: list[RecommendedItem]
    intent:            str
    entities:          list[dict]
    confidence:        float