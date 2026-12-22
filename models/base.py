from datetime import datetime
from extensions import db
C, FK = db.Column, db.ForeignKey
S, I, D = db.String, db.Integer, db.DateTime
def ref(table, **kw):
    return C(I, FK(f"{table}.id", ondelete="RESTRICT"), index=True, **{"nullable": False, **kw})
class Base(db.Model):
    __abstract__ = True
    id = C(I, primary_key=True)
    created_at = C(D, default=datetime.utcnow, nullable=False)
    updated_at = C(D, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
