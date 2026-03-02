from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .user import User, FarmerProfile
from .equipment import Equipment
from .order import Order
from .payment import Payment
from .message import Message
