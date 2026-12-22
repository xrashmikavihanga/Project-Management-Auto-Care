from datetime import date, time, timedelta
from extensions import db
from models import *
from tests.test_auth import app, signed_in, DATA
from tests.test_ai import setup_data

def test_admin_workflow(app):
    customer = signed_in(app)
    car = setup_data()
    center = ServiceCenter(name="C", address="a", phone="1")
    slot = TimeSlot(center=center, slot_date=date.today() + timedelta(days=3), start_time=time(9), end_time=time(11))
    boss = User(full_name="Boss", email="boss@example.com", phone="1", address="x", role="admin")
    boss.set_password("password123")
    package = ServicePackage.query.first()
    booking = Appointment(user=car.owner, vehicle=car, package=package, slot=slot, total_price=50)
    db.session.add_all([boss, booking]); db.session.commit()
    assert customer.get("/admin/").status_code == 403
    assert "/login" in app.test_client().get("/admin/").headers["Location"]
    admin = app.test_client()
    assert admin.post("/login", data={"email": boss.email, "password": "password123"}).headers["Location"] == "/admin/"
    url = f"/admin/appointments/{booking.id}"
    admin.post(url, data={"action": "Service Completed"})
    assert booking.status == "Pending"  # stages cannot be skipped
    for stage in ("Booking Confirmed", "Vehicle Received", "Service In Progress", "Quality Inspection"):
        admin.post(url, data={"action": stage})
    admin.post(url, data={"action": "Service Completed", "mileage": 41000})
    assert booking.status == "Completed" and ServiceRecord.query.one().mileage == 41000
    assert Notification.query.count() == 3
    for path in ("/", "/appointments?q=Test", "/customers", f"/customers/{car.user_id}", "/vehicles",
                 f"/vehicles/{car.id}", "/services", "/services/new", f"/services/{package.id}", "/slots", "/ai"):
        response = admin.get("/admin" + path)
        assert response.status_code == 200, path
        assert car.owner.password_hash.encode() not in response.data
    admin.post("/admin/ai", data={"package": package.id, "km": 7000, "months": 9})
    assert package.rule.interval_km == 7000
    admin.post("/admin/slots", data={"center_id": center.id, "slot_date": str(slot.slot_date),
                                     "start_time": "10:00", "end_time": "12:00"})
    assert TimeSlot.query.count() == 1  # overlap rejected
    admin.post("/admin/services/new", data={"name": "New", "description": "d", "price": "10", "duration_minutes": 30})
    assert ServicePackage.query.filter_by(name="New").count() == 1
