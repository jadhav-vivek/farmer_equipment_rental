from datetime import datetime
from . import db

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipment.id'), nullable=False)
    rental_start_date = db.Column(db.DateTime, nullable=False)
    rental_end_date = db.Column(db.DateTime, nullable=False)
    pickup_location = db.Column(db.String(255), nullable=True)
    pickup_time = db.Column(db.String(50), nullable=True)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(50), default='Pending') # Pending, Active, Completed, Cancelled
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    payment = db.relationship('Payment', backref='order', uselist=False, cascade="all, delete-orphan")
