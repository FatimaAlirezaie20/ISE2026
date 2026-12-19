"""Create the database and add demo data. Run once:  python seed.py
WARNING: this deletes any existing data."""
from werkzeug.security import generate_password_hash

from app import create_app
from db import get_db, init_db

app = create_app()

with app.app_context():
    init_db()
    db = get_db()

    def add_user(username, password, role):
        cur = db.execute(
            "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
            (username, generate_password_hash(password), role))
        return cur.lastrowid

    add_user("admin", "Admin@123", "admin")
    add_user("reception", "Reception@123", "receptionist")

    doctors = [
        ("dr.sara", "Doctor@123", "Dr. Sara Ahmed", "Cardiology", 200),
        ("dr.ali", "Doctor@123", "Dr. Ali Hassan", "General Medicine", 100),
        ("dr.lina", "Doctor@123", "Dr. Lina Karim", "Pediatrics", 150),
    ]
    for username, password, name, specialty, fee in doctors:
        uid = add_user(username, password, "doctor")
        db.execute("INSERT INTO doctors (user_id, full_name, specialty, consultation_fee) "
                   "VALUES (?, ?, ?, ?)", (uid, name, specialty, fee))

    uid = add_user("patient1", "Patient@123", "patient")
    db.execute("INSERT INTO patients (user_id, full_name, date_of_birth, gender, phone) "
               "VALUES (?, ?, ?, ?, ?)", (uid, "Demo Patient", "2000-01-01", "Female", "13800000000"))

    db.commit()

print("Database created at:", app.config["DATABASE"])
print("Demo logins (username / password):")
print("  admin      / Admin@123")
print("  reception  / Reception@123")
print("  dr.sara    / Doctor@123   (also dr.ali, dr.lina)")
print("  patient1   / Patient@123")
