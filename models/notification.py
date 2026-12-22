from .base import *
class Notification(Base):
    __tablename__ = "notifications"
    user_id = ref("users")
    message = C(S(255), nullable=False)
    is_read = C(db.Boolean, default=False, nullable=False)
    user = rel("User", "notifications")
