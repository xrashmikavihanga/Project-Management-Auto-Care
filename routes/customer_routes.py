from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from models import Vehicle, Appointment
bp = Blueprint("customer", __name__)

@bp.get("/")
@login_required
def dashboard():
    if current_user.role != "customer":
        abort(403)  # admin pages arrive in a later phase
    mine = Appointment.query.filter_by(user_id=current_user.id)
    stats = [("Vehicles", "car-front", Vehicle.query.filter_by(user_id=current_user.id, is_active=True).count()),
             ("Pending", "hourglass", mine.filter_by(status="Pending").count()),
             ("Confirmed", "calendar-check", mine.filter_by(status="Confirmed").count()),
             ("Completed", "check-circle", mine.filter_by(status="Completed").count())]
    return render_template("customer/dashboard.html", stats=stats)
