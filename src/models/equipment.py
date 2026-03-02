from datetime import datetime
from . import db

class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    category = db.Column(db.String(50), nullable=True) # e.g., Tractor, Harvester, Hand Tool
    image_url = db.Column(db.String(255), nullable=True)
    price_per_day = db.Column(db.Float, nullable=False)
    price_per_week = db.Column(db.Float, nullable=True)
    price_per_month = db.Column(db.Float, nullable=True)
    available_quantity = db.Column(db.Integer, default=1)
    available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    orders = db.relationship('Order', backref='equipment', lazy=True)
