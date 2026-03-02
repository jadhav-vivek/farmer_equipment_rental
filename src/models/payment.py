from datetime import datetime
from . import db

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('order.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_method = db.Column(db.String(50), nullable=True) # e.g., Card, UPI, Cash
    transaction_id = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), default='Pending') # Pending, Success, Failed
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)
