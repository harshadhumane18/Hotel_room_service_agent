"""MongoDB connection and database operations."""
import os
from typing import Optional, Dict, Any, List
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, OperationFailure
from dotenv import load_dotenv
import logging

from .models import (
    MenuItem, InventoryItem, GuestProfile, Order, 
    ConversationSession, ConversationMessage, OrderItem
)

load_dotenv()
logger = logging.getLogger(__name__)


class DatabaseManager:
    """MongoDB database manager for hotel room service."""
    
    def __init__(self):
        """Initialize database connection."""
        self.mongodb_uri = os.getenv("MONGODB_URI")
        self.database_name = os.getenv("DATABASE_NAME", "hotel_room_service")
        
        if not self.mongodb_uri:
            raise ValueError("MONGODB_URI environment variable is not set")
        
        try:
            self.client = MongoClient(self.mongodb_uri)
            self.db = self.client[self.database_name]
            # Test connection
            self.client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB: {self.database_name}")
        except ConnectionFailure as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    # Menu Collection Operations
    def get_menu_items(self, filters: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Get menu items with optional filters."""
        try:
            collection = self.db.menu
            query = filters or {}
            items = list(collection.find(query))
            # Convert ObjectId to string
            for item in items:
                item['_id'] = str(item['_id'])
            return items
        except Exception as e:
            logger.error(f"Error fetching menu items: {e}")
            return []
    
    def get_menu_item_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Get a single menu item by ID."""
        try:
            collection = self.db.menu
            item = collection.find_one({"item_id": item_id})
            if item:
                item['_id'] = str(item['_id'])
            return item
        except Exception as e:
            logger.error(f"Error fetching menu item {item_id}: {e}")
            return None
    
    def search_menu_items(self, query: str, meal_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search menu items by name or description."""
        try:
            collection = self.db.menu
            search_filter = {
                "$or": [
                    {"name": {"$regex": query, "$options": "i"}},
                    {"description": {"$regex": query, "$options": "i"}}
                ]
            }
            if meal_type:
                search_filter["meal_type"] = meal_type
            items = list(collection.find(search_filter))
            for item in items:
                item['_id'] = str(item['_id'])
            return items
        except Exception as e:
            logger.error(f"Error searching menu items: {e}")
            return []
    
    # Inventory Collection Operations
    def check_inventory(self, menu_item_id: str) -> Optional[Dict[str, Any]]:
        """Check inventory for a menu item."""
        try:
            collection = self.db.inventory
            inventory = collection.find_one({"menu_item_id": menu_item_id})
            if inventory:
                inventory['_id'] = str(inventory['_id'])
            return inventory
        except Exception as e:
            logger.error(f"Error checking inventory for {menu_item_id}: {e}")
            return None
    
    def is_item_available(self, menu_item_id: str, quantity: int = 1) -> bool:
        """Check if item is available in requested quantity."""
        inventory = self.check_inventory(menu_item_id)
        if not inventory:
            return False
        return inventory.get("stock_quantity", 0) >= quantity
    
    def update_inventory(self, menu_item_id: str, quantity: int) -> bool:
        """Update inventory quantity (decrease when order placed)."""
        try:
            collection = self.db.inventory
            result = collection.update_one(
                {"menu_item_id": menu_item_id},
                {"$inc": {"stock_quantity": -quantity}, 
                 "$set": {"last_updated": datetime.utcnow()}}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating inventory: {e}")
            return False
    
    # Guest Profile Operations
    def get_guest_profile(self, guest_id: str) -> Optional[Dict[str, Any]]:
        """Get guest profile by ID."""
        try:
            collection = self.db.guest_profile
            guest = collection.find_one({"guest_id": guest_id})
            if guest:
                guest['_id'] = str(guest['_id'])
            return guest
        except Exception as e:
            logger.error(f"Error fetching guest profile {guest_id}: {e}")
            return None
    
    def create_guest_profile(self, guest_data: Dict[str, Any]) -> bool:
        """Create a new guest profile."""
        try:
            collection = self.db.guest_profile
            guest_data["created_at"] = datetime.utcnow()
            guest_data["updated_at"] = datetime.utcnow()
            result = collection.insert_one(guest_data)
            return result.inserted_id is not None
        except Exception as e:
            logger.error(f"Error creating guest profile: {e}")
            return False
    
    def update_guest_profile(self, guest_id: str, updates: Dict[str, Any]) -> bool:
        """Update guest profile."""
        try:
            collection = self.db.guest_profile
            updates["updated_at"] = datetime.utcnow()
            result = collection.update_one(
                {"guest_id": guest_id},
                {"$set": updates}
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating guest profile: {e}")
            return False
    
    # Order Operations
    def create_order(self, order_data: Dict[str, Any]) -> Optional[str]:
        """Create a new order."""
        try:
            collection = self.db.orders
            order_data["created_at"] = datetime.utcnow()
            order_data["updated_at"] = datetime.utcnow()
            result = collection.insert_one(order_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error creating order: {e}")
            return None
    
    def get_guest_orders(self, guest_id: str) -> List[Dict[str, Any]]:
        """Get all orders for a guest."""
        try:
            collection = self.db.orders
            orders = list(collection.find({"guest_id": guest_id}).sort("created_at", -1))
            for order in orders:
                order['_id'] = str(order['_id'])
            return orders
        except Exception as e:
            logger.error(f"Error fetching guest orders: {e}")
            return []
    
    # Conversation Session Operations
    def get_or_create_session(self, guest_id: str, session_id: Optional[str] = None) -> Dict[str, Any]:
        """Get existing session or create a new one."""
        try:
            collection = self.db.conversation_session
            
            if session_id:
                session = collection.find_one({"session_id": session_id, "is_active": True})
                if session:
                    session['_id'] = str(session['_id'])
                    return session
            
            # Create new session
            new_session_id = session_id or f"SESSION_{guest_id}_{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"
            session_data = {
                "session_id": new_session_id,
                "guest_id": guest_id,
                "messages": [],
                "context": {},
                "current_order_draft": None,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "is_active": True
            }
            result = collection.insert_one(session_data)
            session_data['_id'] = str(result.inserted_id)
            return session_data
        except Exception as e:
            logger.error(f"Error getting/creating session: {e}")
            raise
    
    def add_message_to_session(self, session_id: str, role: str, content: str) -> bool:
        """Add a message to conversation session."""
        try:
            collection = self.db.conversation_session
            message = {
                "role": role,
                "content": content,
                "timestamp": datetime.utcnow()
            }
            result = collection.update_one(
                {"session_id": session_id},
                {
                    "$push": {"messages": message},
                    "$set": {"updated_at": datetime.utcnow()}
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error adding message to session: {e}")
            return False
    
    def update_session_context(self, session_id: str, context: Dict[str, Any]) -> bool:
        """Update session context."""
        try:
            collection = self.db.conversation_session
            result = collection.update_one(
                {"session_id": session_id},
                {
                    "$set": {
                        "context": context,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating session context: {e}")
            return False
    
    def update_order_draft(self, session_id: str, draft: Optional[Dict[str, Any]]) -> bool:
        """Update current order draft in session."""
        try:
            collection = self.db.conversation_session
            result = collection.update_one(
                {"session_id": session_id},
                {
                    "$set": {
                        "current_order_draft": draft,
                        "updated_at": datetime.utcnow()
                    }
                }
            )
            return result.modified_count > 0
        except Exception as e:
            logger.error(f"Error updating order draft: {e}")
            return False
    
    def get_session_history(self, session_id: str) -> List[Dict[str, Any]]:
        """Get conversation history from session."""
        try:
            collection = self.db.conversation_session
            session = collection.find_one({"session_id": session_id})
            if session and session.get("messages"):
                return session["messages"]
            return []
        except Exception as e:
            logger.error(f"Error fetching session history: {e}")
            return []
    
    def close(self):
        """Close database connection."""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")