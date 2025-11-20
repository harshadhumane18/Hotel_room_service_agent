"""Database models and schemas for MongoDB collections."""
from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, Field
from enum import Enum


class MealType(str, Enum):
    """Meal type enumeration."""
    BREAKFAST = "breakfast"
    LUNCH = "lunch"
    DINNER = "dinner"
    SNACK = "snack"
    BEVERAGE = "beverage"


class DietaryPreference(str, Enum):
    """Dietary preference enumeration."""
    VEGETARIAN = "vegetarian"
    VEGAN = "vegan"
    GLUTEN_FREE = "gluten_free"
    DAIRY_FREE = "dairy_free"
    NUT_FREE = "nut_free"
    KETO = "keto"
    NONE = "none"


class OrderStatus(str, Enum):
    """Order status enumeration."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PREPARING = "preparing"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# MongoDB Collection Schemas (Pydantic models for validation)

class MenuItem(BaseModel):
    """Menu item schema."""
    item_id: str
    name: str
    description: str
    price: float
    meal_type: MealType
    category: str
    dietary_tags: List[str] = []
    allergens: List[str] = []
    preparation_time: int = Field(default=15, description="Preparation time in minutes")
    available_hours: Optional[Dict[str, List[str]]] = None  # {"breakfast": ["06:00", "11:00"]}
    
    class Config:
        json_schema_extra = {
            "example": {
                "item_id": "MENU001",
                "name": "Continental Breakfast",
                "description": "Toast, eggs, bacon, and coffee",
                "price": 15.99,
                "meal_type": "breakfast",
                "category": "Breakfast",
                "dietary_tags": [],
                "allergens": ["gluten", "eggs", "dairy"],
                "preparation_time": 20,
                "available_hours": {"breakfast": ["06:00", "11:00"]}
            }
        }


class InventoryItem(BaseModel):
    """Inventory item schema."""
    item_id: str
    menu_item_id: str
    stock_quantity: int
    min_threshold: int = 5
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "item_id": "INV001",
                "menu_item_id": "MENU001",
                "stock_quantity": 50,
                "min_threshold": 5
            }
        }


class GuestProfile(BaseModel):
    """Guest profile schema."""
    guest_id: str
    name: str
    room_number: str
    dietary_preferences: List[DietaryPreference] = []
    allergies: List[str] = []
    preferences: Dict[str, Any] = {}
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "guest_id": "GUEST001",
                "name": "John Doe",
                "room_number": "101",
                "dietary_preferences": ["vegetarian"],
                "allergies": ["nuts"],
                "preferences": {"spice_level": "mild"}
            }
        }


class OrderItem(BaseModel):
    """Order item schema."""
    menu_item_id: str
    quantity: int
    special_instructions: Optional[str] = None


class Order(BaseModel):
    """Order schema."""
    order_id: str
    guest_id: str
    items: List[OrderItem]
    total_amount: float
    status: OrderStatus = OrderStatus.PENDING
    special_instructions: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Config:
        json_schema_extra = {
            "example": {
                "order_id": "ORD001",
                "guest_id": "GUEST001",
                "items": [
                    {"menu_item_id": "MENU001", "quantity": 1, "special_instructions": "No bacon"}
                ],
                "total_amount": 15.99,
                "status": "pending"
            }
        }


class ConversationMessage(BaseModel):
    """Conversation message schema."""
    role: str  # "user" or "assistant"
    content: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ConversationSession(BaseModel):
    """Conversation session schema."""
    session_id: str
    guest_id: str
    messages: List[ConversationMessage] = []
    context: Dict[str, Any] = {}
    current_order_draft: Optional[Dict[str, Any]] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    is_active: bool = True
    
    class Config:
        json_schema_extra = {
            "example": {
                "session_id": "SESSION001",
                "guest_id": "GUEST001",
                "messages": [],
                "context": {},
                "current_order_draft": None,
                "is_active": True
            }
        }