"""Direct database and password verification test"""
from database import SessionLocal
import models
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

db = SessionLocal()

# Check if admin user exists
user = db.query(models.User).filter(models.User.username == "admin").first()

if user:
    print(f"✓ User found: {user.username}")
    print(f"  Email: {user.email}")
    print(f"  Is Admin: {user.is_admin}")
    print(f"  Hash (first 60 chars): {user.hashed_password[:60]}")
    
    # Test password verification
    test_password = "admin123"
    try:
        result = pwd_context.verify(test_password, user.hashed_password)
        print(f"\n✓ Password verification result: {result}")
        if result:
            print("  ✅ Password 'admin123' MATCHES the hash!")
        else:
            print("  ❌ Password 'admin123' DOES NOT MATCH the hash!")
    except Exception as e:
        print(f"\n❌ Error verifying password: {e}")
else:
    print("❌ No admin user found in database!")

db.close()
