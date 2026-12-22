from datetime import date, time, timedelta
from extensions import db
from models import Appointment, ServicePackage, ServiceCenter, TimeSlot
from tests.test_auth import app, signed_in, DATA
from tests.test_ai import setup_data

def test_booking_lifecycle_and_ownership(app):
    client = signed_in(app)
    car = setup_data()
    center = ServiceCenter(name="C", address="a", phone="1")
    day = date.today() + timedelta(days=3)
    slot = TimeSlot(center=center, slot_date=day, start_time=time(9), end_time=time(11))
    db.session.add(slot); db.session.commit()
    ids = dict(vehicle=car.id, package=ServicePackage.query.first().id, center=center.id, slot=slot.id, date=str(day))
    url = f"/api/slots?center={center.id}&date={day}&package={ids['package']}"
    assert len(client.get(url).json["slots"]) == 1
    assert client.get(url.replace(str(day), "2000-01-01")).status_code == 400
    assert client.post("/book", data=ids).status_code == 302
    assert client.get(url).json["slots"] == []
    assert b"just been booked" in client.post("/book", data=ids).data
    number = Appointment.query.one().id
    for path in ("/services/", f"/services/{ids['package']}", "/appointments", f"/appointments/{number}",
                 f"/appointments/{number}/confirmation", "/book"):
        assert client.get(path).status_code == 200, path

    other = app.test_client()
    other.post("/register", data={**DATA, "email": "o@example.com"})
    other.post("/login", data={**DATA, "email": "o@example.com"})
    assert other.get(f"/appointments/{number}").status_code == 404
    assert other.post(f"/appointments/{number}/cancel").status_code == 404
    assert b"Choose your vehicle" in other.post("/book", data=ids).data

    client.post(f"/appointments/{number}/cancel")
    assert db.session.get(Appointment, number).status == "Cancelled"
    assert len(client.get(url).json["slots"]) == 1
    assert client.post("/book", data=ids).status_code == 302
