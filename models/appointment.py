from .base import *
STATUSES = ("Pending", "Confirmed", "In Progress", "Completed", "Cancelled")
class TimeSlot(Base):
    __tablename__ = "time_slots"
    __table_args__ = (db.UniqueConstraint("center_id", "slot_date", "start_time"),)
    center_id = ref("service_centers")
    slot_date = C(db.Date, nullable=False, index=True)
    start_time, end_time = C(db.Time, nullable=False), C(db.Time, nullable=False)
    is_enabled = C(db.Boolean, default=True, nullable=False)
class Appointment(Base):
    __tablename__ = "appointments"
    user_id, vehicle_id = ref("users"), ref("vehicles")
    package_id, slot_id = ref("service_packages"), ref("time_slots")
    # Equals slot_id while booked, NULL once cancelled: blocks double booking.
    active_slot_id = C(I, unique=True)
    total_price = C(db.Numeric(10, 2), nullable=False)
    status = C(db.Enum(*STATUSES), default="Pending", nullable=False, index=True)
