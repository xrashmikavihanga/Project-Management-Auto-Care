from datetime import date
from ai.recommendation_model import load_model, ENGINE_ONLY
from ai.recommendation_service import recommend
from ai.train_model import train
from extensions import db
from models import Vehicle, User, ServicePackage, ServiceRule
from tests.test_auth import app, signed_in

def setup_data(fuel="Petrol"):
    user = User.query.first()
    for name in ("Engine Oil Change", "Brake Inspection"):
        p = ServicePackage(name=name, description="d", price=1, duration_minutes=30)
        p.rule = ServiceRule(interval_km=5000, interval_months=6)
        db.session.add(p)
    car = Vehicle(owner=user, brand="A", model="B", year=2020, mileage=40000, registration_number="T-1",
                  fuel_type=fuel, transmission="Auto", category="Sedan", driving_pattern="City")
    db.session.add(car); db.session.commit()
    return car

def test_rules_only_fallback_and_electric(app, tmp_path):
    signed_in(app)
    car = setup_data("Electric")
    assert load_model(tmp_path / "missing") is None
    (tmp_path / "bad").write_text("broken")
    assert load_model(tmp_path / "bad") is None
    results, _, _ = recommend(car)
    assert results and not ENGINE_ONLY & {r["package"].name for r in results}
def test_trained_model_and_page(app, tmp_path):
    client = signed_in(app)
    car = setup_data()
    model = train(tmp_path / "m.joblib", tmp_path / "d.csv")
    results, _, used = recommend(car, model)
    assert used and results[0]["priority"] == "High"
    assert b"not a mechanical diagnosis" in client.get("/recommendations").data
    assert client.get("/recommendations?vehicle=999").status_code == 404
