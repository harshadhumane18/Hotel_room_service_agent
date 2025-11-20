"""Agent tools for menu search, inventory check, and validation."""
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AgentTools:
    """Tools for the hotel room service agent."""
    
    def __init__(self, db_manager):
        """Initialize tools with database manager."""
        self.db = db_manager
    
    def search_menu(self, query: str, meal_type: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search for menu items by name or description.
        
        Args:
            query: Search query (item name or description)
            meal_type: Optional meal type filter (breakfast, lunch, dinner, snack, beverage)
            
        Returns:
            List of matching menu items
        """
        try:
            items = self.db.search_menu_items(query, meal_type)
            logger.info(f"Found {len(items)} menu items for query: {query}")
            return items[:5]  # Limit to top 5 results
        except Exception as e:
            logger.error(f"Error searching menu: {e}")
            return []
    
    def check_availability(self, menu_item_id: str, quantity: int = 1) -> Dict[str, Any]:
        """Check if menu item is available in inventory.
        
        Args:
            menu_item_id: ID of the menu item
            quantity: Requested quantity
            
        Returns:
            Dictionary with availability status and details
        """
        try:
            inventory = self.db.check_inventory(menu_item_id)
            if not inventory:
                return {
                    "available": False,
                    "reason": "Item not found in inventory"
                }
            
            stock = inventory.get("stock_quantity", 0)
            available = stock >= quantity
            
            return {
                "available": available,
                "stock_quantity": stock,
                "requested_quantity": quantity,
                "reason": "In stock" if available else f"Only {stock} available"
            }
        except Exception as e:
            logger.error(f"Error checking availability: {e}")
            return {"available": False, "reason": "Error checking inventory"}
    
    def check_time_restriction(self, menu_item: Dict[str, Any]) -> Dict[str, Any]:
        """Check if menu item is available at current time.
        
        Args:
            menu_item: Menu item dictionary
            
        Returns:
            Dictionary with time restriction status
        """
        try:
            current_hour = datetime.now().hour
            available_hours = menu_item.get("available_hours")
            
            if not available_hours:
                return {"available": True, "reason": "No time restrictions"}
            
            meal_type = menu_item.get("meal_type", "")
            hours = available_hours.get(meal_type)
            
            if not hours:
                return {"available": True, "reason": "No time restrictions for this meal type"}
            
            if len(hours) >= 2:
                start_hour = int(hours[0].split(":")[0])
                end_hour = int(hours[1].split(":")[0])
                
                if start_hour <= current_hour < end_hour:
                    return {
                        "available": True,
                        "reason": f"Available between {hours[0]} and {hours[1]}"
                    }
                else:
                    return {
                        "available": False,
                        "reason": f"Only available between {hours[0]} and {hours[1]}"
                    }
            
            return {"available": True, "reason": "Time restriction check passed"}
        except Exception as e:
            logger.error(f"Error checking time restriction: {e}")
            return {"available": True, "reason": "Could not verify time restrictions"}
    
    def check_dietary_conflict(self, menu_item: Dict[str, Any], guest_profile: Dict[str, Any]) -> Dict[str, Any]:
        """Check if menu item conflicts with guest's dietary preferences or allergies.
        
        Args:
            menu_item: Menu item dictionary
            guest_profile: Guest profile dictionary
            
        Returns:
            Dictionary with dietary conflict status
        """
        try:
            conflicts = []
            warnings = []
            
            # Check allergies
            guest_allergies = guest_profile.get("allergies", [])
            item_allergens = menu_item.get("allergens", [])
            
            for allergen in item_allergens:
                if allergen.lower() in [a.lower() for a in guest_allergies]:
                    conflicts.append(f"Contains {allergen} (allergy)")
            
            # Check dietary preferences
            dietary_prefs = guest_profile.get("dietary_preferences", [])
            item_tags = menu_item.get("dietary_tags", [])
            
            # Vegetarian check
            if "vegetarian" in [d.lower() for d in dietary_prefs]:
                non_veg_keywords = ["meat", "chicken", "beef", "pork", "bacon", "sausage"]
                item_desc = (menu_item.get("name", "") + " " + menu_item.get("description", "")).lower()
                if any(keyword in item_desc for keyword in non_veg_keywords):
                    conflicts.append("Contains meat (vegetarian preference)")
            
            # Vegan check
            if "vegan" in [d.lower() for d in dietary_prefs]:
                non_vegan_keywords = ["dairy", "milk", "cheese", "egg", "butter", "cream"]
                item_desc = (menu_item.get("name", "") + " " + menu_item.get("description", "")).lower()
                if any(keyword in item_desc for keyword in non_vegan_keywords):
                    conflicts.append("Contains animal products (vegan preference)")
            
            # Gluten-free check
            if "gluten_free" in [d.lower() for d in dietary_prefs]:
                if "gluten" in item_allergens:
                    conflicts.append("Contains gluten (gluten-free preference)")
            
            if conflicts:
                return {
                    "conflict": True,
                    "reason": "; ".join(conflicts),
                    "warnings": warnings
                }
            
            return {
                "conflict": False,
                "reason": "No dietary conflicts",
                "warnings": warnings
            }
        except Exception as e:
            logger.error(f"Error checking dietary conflict: {e}")
            return {"conflict": False, "reason": "Could not verify dietary compatibility"}
    
    def get_guest_info(self, guest_id: str) -> Optional[Dict[str, Any]]:
        """Get guest profile information.
        
        Args:
            guest_id: Guest ID
            
        Returns:
            Guest profile dictionary or None
        """
        try:
            return self.db.get_guest_profile(guest_id)
        except Exception as e:
            logger.error(f"Error getting guest info: {e}")
            return None
    
    def calculate_order_total(self, items: List[Dict[str, Any]]) -> float:
        """Calculate total amount for order items.
        
        Args:
            items: List of order items with menu_item_id and quantity
            
        Returns:
            Total amount
        """
        try:
            total = 0.0
            for item in items:
                menu_item = self.db.get_menu_item_by_id(item.get("menu_item_id"))
                if menu_item:
                    price = menu_item.get("price", 0)
                    quantity = item.get("quantity", 1)
                    total += price * quantity
            return round(total, 2)
        except Exception as e:
            logger.error(f"Error calculating order total: {e}")
            return 0.0