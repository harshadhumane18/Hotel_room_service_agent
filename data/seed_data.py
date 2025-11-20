"""Seed script to populate MongoDB with initial data."""
import os
import sys
from datetime import datetime
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))
 
from database.connection import DatabaseManager

load_dotenv()


def seed_database():
    """Seed database with initial menu, inventory, and guest data."""
    db = DatabaseManager()
    
    print("Seeding database...")
    
    # Menu Items
    menu_items = [
        {
            "item_id": "MENU001",
            "name": "Continental Breakfast",
            "description": "Toast, scrambled eggs, bacon, hash browns, and coffee",
            "price": 15.99,
            "meal_type": "breakfast",
            "category": "Breakfast",
            "dietary_tags": [],
            "allergens": ["gluten", "eggs", "dairy"],
            "preparation_time": 20,
            "available_hours": {"breakfast": ["06:00", "11:00"]}
        },
        {
            "item_id": "MENU002",
            "name": "Vegetarian Breakfast",
            "description": "Avocado toast, scrambled eggs (or tofu), fresh fruit, and tea",
            "price": 14.99,
            "meal_type": "breakfast",
            "category": "Breakfast",
            "dietary_tags": ["vegetarian"],
            "allergens": ["gluten", "eggs"],
            "preparation_time": 15,
            "available_hours": {"breakfast": ["06:00", "11:00"]}
        },
        {
            "item_id": "MENU003",
            "name": "Caesar Salad",
            "description": "Fresh romaine lettuce with Caesar dressing, parmesan, and croutons",
            "price": 12.99,
            "meal_type": "lunch",
            "category": "Salads",
            "dietary_tags": [],
            "allergens": ["gluten", "dairy", "eggs"],
            "preparation_time": 10,
            "available_hours": {"lunch": ["11:00", "15:00"]}
        },
        {
            "item_id": "MENU004",
            "name": "Grilled Chicken Sandwich",
            "description": "Grilled chicken breast with lettuce, tomato, and mayo on brioche bun",
            "price": 16.99,
            "meal_type": "lunch",
            "category": "Sandwiches",
            "dietary_tags": [],
            "allergens": ["gluten", "eggs"],
            "preparation_time": 15,
            "available_hours": {"lunch": ["11:00", "15:00"]}
        },
        {
            "item_id": "MENU005",
            "name": "Vegan Burger",
            "description": "Plant-based burger patty with lettuce, tomato, and special sauce",
            "price": 14.99,
            "meal_type": "lunch",
            "category": "Burgers",
            "dietary_tags": ["vegan", "vegetarian"],
            "allergens": [],
            "preparation_time": 12,
            "available_hours": {"lunch": ["11:00", "15:00"], "dinner": ["17:00", "22:00"]}
        },
        {
            "item_id": "MENU006",
            "name": "Pasta Carbonara",
            "description": "Creamy pasta with bacon, parmesan, and egg",
            "price": 18.99,
            "meal_type": "dinner",
            "category": "Pasta",
            "dietary_tags": [],
            "allergens": ["gluten", "dairy", "eggs"],
            "preparation_time": 20,
            "available_hours": {"dinner": ["17:00", "22:00"]}
        },
        {
            "item_id": "MENU007",
            "name": "Vegetarian Pasta",
            "description": "Marinara sauce with fresh vegetables over pasta",
            "price": 16.99,
            "meal_type": "dinner",
            "category": "Pasta",
            "dietary_tags": ["vegetarian"],
            "allergens": ["gluten"],
            "preparation_time": 18,
            "available_hours": {"dinner": ["17:00", "22:00"]}
        },
        {
            "item_id": "MENU008",
            "name": "Coffee",
            "description": "Freshly brewed coffee",
            "price": 3.99,
            "meal_type": "beverage",
            "category": "Beverages",
            "dietary_tags": ["vegan"],
            "allergens": [],
            "preparation_time": 5,
            "available_hours": None
        },
        {
            "item_id": "MENU009",
            "name": "Fresh Orange Juice",
            "description": "Freshly squeezed orange juice",
            "price": 4.99,
            "meal_type": "beverage",
            "category": "Beverages",
            "dietary_tags": ["vegan", "vegetarian"],
            "allergens": [],
            "preparation_time": 3,
            "available_hours": None
        },
        {
            "item_id": "MENU010",
            "name": "Chocolate Cake",
            "description": "Rich chocolate cake with frosting",
            "price": 8.99,
            "meal_type": "snack",
            "category": "Desserts",
            "dietary_tags": [],
            "allergens": ["gluten", "dairy", "eggs"],
            "preparation_time": 5,
            "available_hours": None
        }
    ]
    
    # Insert menu items
    print("Inserting menu items...")
    menu_collection = db.db.menu
    menu_collection.delete_many({})  # Clear existing
    menu_collection.insert_many(menu_items)
    print(f"✓ Inserted {len(menu_items)} menu items")
    
    # Inventory Items
    inventory_items = [
        {
            "item_id": f"INV{i:03d}",
            "menu_item_id": item["item_id"],
            "stock_quantity": 50 if i < 8 else 30,
            "min_threshold": 5,
            "last_updated": datetime.utcnow()
        }
        for i, item in enumerate(menu_items, 1)
    ]
    
    # Make some items low stock for testing
    inventory_items[0]["stock_quantity"] = 2  # Continental Breakfast - low stock
    inventory_items[5]["stock_quantity"] = 0  # Vegan Burger - out of stock
    
    print("Inserting inventory items...")
    inventory_collection = db.db.inventory
    inventory_collection.delete_many({})  # Clear existing
    inventory_collection.insert_many(inventory_items)
    print(f"✓ Inserted {len(inventory_items)} inventory items")
    
    # Sample Guest Profiles
    guest_profiles = [
        {
            "guest_id": "GUEST001",
            "name": "John Doe",
            "room_number": "101",
            "dietary_preferences": [],
            "allergies": ["nuts"],
            "preferences": {"spice_level": "mild"},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "guest_id": "GUEST002",
            "name": "Jane Smith",
            "room_number": "205",
            "dietary_preferences": ["vegetarian"],
            "allergies": [],
            "preferences": {},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        },
        {
            "guest_id": "GUEST003",
            "name": "Bob Johnson",
            "room_number": "312",
            "dietary_preferences": ["vegan"],
            "allergies": ["dairy"],
            "preferences": {},
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
    ]
    
    print("Inserting guest profiles...")
    guest_collection = db.db.guest_profile
    guest_collection.delete_many({})  # Clear existing
    guest_collection.insert_many(guest_profiles)
    print(f"✓ Inserted {len(guest_profiles)} guest profiles")
    
    print("\n✓ Database seeding completed successfully!")
    db.close()


if __name__ == "__main__":
    seed_database()