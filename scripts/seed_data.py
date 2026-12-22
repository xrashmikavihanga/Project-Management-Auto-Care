import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from getpass import getpass
from app import create_app
from extensions import db
from models import User, ServicePackage
with create_app().app_context():
    email = input("Admin email: ").strip().lower()
    if not User.query.filter_by(email=email).first():
        pw = getpass("Admin password (8+ characters): ")
        if len(pw) < 8: sys.exit("Password too short.")
        admin = User(full_name="Demo Admin", email=email, phone="0000000000", address="-", role="admin")
        admin.set_password(pw); db.session.add(admin)
    for name, price, mins in [("Engine Oil Change", 8500, 45), ("Tire Rotation", 3000, 30), ("Brake Inspection", 4000, 45), ("Full Vehicle Inspection", 12000, 120)]:
        if not ServicePackage.query.filter_by(name=name).first():
            db.session.add(ServicePackage(name=name, description=f"Demo package: {name}", price=price, duration_minutes=mins))
    db.session.commit(); print("Seeded.")
