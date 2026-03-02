import os
from flask import Flask
from src.config import Config
from src.models import db
from src.routes.auth_routes import auth_bp
from src.routes.equipment_routes import equipment_bp
from src.routes.order_routes import order_bp
from src.routes.ui_routes import ui_bp
from src.routes.message_routes import message_bp

# Need template_folder and static_folder relative to main.py
base_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, template_folder=os.path.join(base_dir, 'templates'), static_folder=os.path.join(base_dir, 'static'))
app.config.from_object(Config)
app.secret_key = app.config.get("SECRET_KEY", "fallback_secret_123")

db.init_app(app)

with app.app_context():
    db.create_all()

app.register_blueprint(ui_bp)
app.register_blueprint(auth_bp, url_prefix="/auth")
app.register_blueprint(equipment_bp) # handles /api/equipment
app.register_blueprint(order_bp) # handles /api/rent
app.register_blueprint(message_bp) # handles /api/messages

if __name__ == "__main__":
    app.run(debug=True, port=5000)
