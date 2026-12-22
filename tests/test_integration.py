import re
from datetime import date, time, timedelta
from extensions import db
from models import *
from services.notification_service import notify, send_reminders
from tests.test_auth import app, signed_in, DATA
from tests.test_ai import setup_data

def crawl(client, start):
    seen, queue = set(), [start]
    while queue:
        url = queue.pop()
        if url in seen:
            continue
        seen.add(url)
        response = client.get(url)
        assert response.status_code == 200, url
        if not url.startswith("/static"):
            links = re.findall(r'(?:href|src|data-slots)="(/[^"#]*)"', response.get_data(as_text=True))
            queue += [u.replace("&amp;", "&") for u in links if u != "/api/slots"]
    return seen

def test_links_notifications_and_vehicles(app):
    client = signed_in(app)
    car = setup_data()
    center = ServiceCenter(name="C", address="a", phone="1")
    slot = TimeSlot(center=center, slot_date=date.today() + timedelta(days=3), start_time=time(9), end_time=time(11))
    db.session.add(slot); db.session.commit()
    client.post("/book", data=dict(vehicle=car.id, package=ServicePackage.query.first().id, center=center.id,
                                   slot=slot.id, date=str(slot.slot_date)))
    assert send_reminders() == 1 and send_reminders() == 0  # booked service skipped, no repeats
    booking = Appointment.query.one()
    notify(car.user_id, "Linked", appointment_id=booking.id); db.session.commit()
    assert len(crawl(client, "/")) > 12
    first = Notification.query.first().id
    other = app.test_client()
    other.post("/register", data={**DATA, "email": "o@example.com"})
    other.post("/login", data={**DATA, "email": "o@example.com"})
    assert other.post(f"/notifications/{first}/read").status_code == 404
    assert other.get(f"/vehicles/{car.id}").status_code == 404
    client.post("/notifications/read-all")
    assert Notification.query.filter_by(is_read=False).count() == 0
    new = dict(brand="X", model="Y", year=2022, mileage=10, registration_number="ab-1", fuel_type="Petrol",
               transmission="Manual", category="Hatchback", driving_pattern="Mixed")
    assert client.post("/vehicles/new", data=new).status_code == 302
    assert b"already on record" in client.post("/vehicles/new", data=new).data
    client.post(f"/vehicles/{car.id}/delete")
    assert car.is_active  # blocked by the open booking

    User.query.filter_by(email="o@example.com").one().role = "admin"; db.session.commit()
    assert len(crawl(other, "/admin/")) > 10
    url = f"/admin/appointments/{booking.id}"
    for stage in ("Booking Confirmed", "Vehicle Received", "Service In Progress", "Quality Inspection"):
        other.post(url, data={"action": stage})
    other.post(url, data={"action": "Service Completed", "mileage": 40100})
    other.post(url, data={"action": "ready"}); other.post(url, data={"action": "ready"})
    assert Notification.query.filter_by(event_key=f"ready:{booking.id}").count() == 1
    crawl(other, "/admin/appointments")
