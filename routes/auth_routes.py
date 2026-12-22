from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired as Req, Email, Length, EqualTo, Regexp
from sqlalchemy.exc import IntegrityError
from extensions import db
from models import User
bp = Blueprint("auth", __name__)

class LoginForm(FlaskForm):
    email = StringField("Email", [Req(), Email()])
    password = PasswordField("Password", [Req()])
    submit = SubmitField("Log in")
class RegisterForm(FlaskForm):
    full_name = StringField("Full name", [Req(), Length(max=120)])
    email = StringField("Email", [Req(), Email(), Length(max=190)])
    phone = StringField("Phone number", [Req(), Regexp(r"^\+?[0-9 ]{9,19}$", message="Enter a valid phone number.")])
    address = StringField("Address", [Req(), Length(max=255)])
    password = PasswordField("Password", [Req(), Length(min=8, max=128)])
    confirm = PasswordField("Confirm password", [Req(), EqualTo("password", "Passwords must match.")])
    submit = SubmitField("Create account")

@bp.route("/register", methods=["GET", "POST"])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(full_name=form.full_name.data.strip(), email=form.email.data.strip().lower(),
                    phone=form.phone.data.strip(), address=form.address.data.strip())
        user.set_password(form.password.data)
        try:
            db.session.add(user)
            db.session.commit()
            flash("Account created. Log in to continue.", "success")
            return redirect(url_for("auth.login"))
        except IntegrityError:
            db.session.rollback()
            form.email.errors.append("This email is already registered.")
    return render_template("auth/form.html", form=form, title="Create account")

@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("customer.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.strip().lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            return redirect(url_for("customer.dashboard"))
        flash("Email or password is incorrect.", "danger")
    return render_template("auth/form.html", form=form, title="Log in")

@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
