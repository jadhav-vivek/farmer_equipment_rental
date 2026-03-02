from flask import Blueprint

# Just expose the module
from .ui_routes import ui_bp
from .auth_routes import auth_bp
from .equipment_routes import equipment_bp
from .order_routes import order_bp
