"""Seed script using bcrypt directly"""
from database import SessionLocal, Base, engine
import models
import bcrypt

# Ensure tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

# Delete existing admin if any
existing = db.query(models.User).filter(models.User.username == "admin").first()
if existing:
    db.delete(existing)
    db.commit()
    print("Deleted old admin user")

# Create fresh hash for admin123 using bcrypt directly
password = "admin123"
hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

admin = models.User(
    username="admin",
    email="admin@secure-ml.org",
    hashed_password=hashed_pw,
    is_active=True,
    is_admin=True
)
db.add(admin)
db.commit()
print("✓ Admin user created successfully!")
print("  Username: admin")
print("  Password: admin123")

db.close()
