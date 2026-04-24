from database import SessionLocal
from models import Product

def seed_data():
    db = SessionLocal()

    # Prevent duplicate insert
    if db.query(Product).first():
        print("Data already exists, skipping insert")
        db.close()
        return

    products = [
        {"name": "apple", "stock": 100, "price": 50},
        {"name": "banana", "stock": 200, "price": 20},
        {"name": "milk", "stock": 80, "price": 60},
        {"name": "bread", "stock": 60, "price": 40},
        {"name": "rice", "stock": 300, "price": 70},
        {"name": "sugar", "stock": 150, "price": 45},
        {"name": "oil", "stock": 90, "price": 120},
        {"name": "salt", "stock": 200, "price": 20},
        {"name": "tea", "stock": 75, "price": 150},
        {"name": "coffee", "stock": 50, "price": 200},
        {"name": "butter", "stock": 40, "price": 180},
        {"name": "cheese", "stock": 35, "price": 220},
        {"name": "eggs", "stock": 180, "price": 6},
        {"name": "curd", "stock": 70, "price": 50},
        {"name": "paneer", "stock": 55, "price": 300},
        {"name": "flour", "stock": 250, "price": 45},
        {"name": "dal", "stock": 160, "price": 90},
        {"name": "chocolate", "stock": 120, "price": 30},
        {"name": "biscuits", "stock": 200, "price": 25},
        {"name": "noodles", "stock": 140, "price": 35},
        {"name": "juice", "stock": 110, "price": 60},
        {"name": "soft drink", "stock": 95, "price": 40},
        {"name": "water bottle", "stock": 300, "price": 20},
        {"name": "soap", "stock": 180, "price": 35},
        {"name": "shampoo", "stock": 90, "price": 150},
        {"name": "toothpaste", "stock": 130, "price": 90},
        {"name": "toothbrush", "stock": 140, "price": 50},
        {"name": "detergent", "stock": 100, "price": 220},
        {"name": "floor cleaner", "stock": 60, "price": 180},
        {"name": "handwash", "stock": 85, "price": 120},
        {"name": "sanitizer", "stock": 75, "price": 100},
        {"name": "chips", "stock": 160, "price": 20},
        {"name": "namkeen", "stock": 150, "price": 30},
        {"name": "ice cream", "stock": 50, "price": 250},
        {"name": "frozen peas", "stock": 45, "price": 90},
        {"name": "ketchup", "stock": 70, "price": 110},
        {"name": "mayonnaise", "stock": 55, "price": 130},
        {"name": "honey", "stock": 40, "price": 250},
        {"name": "jam", "stock": 60, "price": 150},
        {"name": "oats", "stock": 90, "price": 140}
    ]

    for p in products:
        db.add(Product(**p))

    db.commit()
    db.close()
    print("Products inserted successfully!")

if __name__ == "__main__":
    seed_data()