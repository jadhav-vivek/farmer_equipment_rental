from flask import Blueprint, request, jsonify, session
from flask_bcrypt import Bcrypt
from src.models.user import User, FarmerProfile
from src.models import db

auth_bp = Blueprint("auth", __name__)
bcrypt = Bcrypt()

@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.json
    hashed_pw = bcrypt.generate_password_hash(data["password"]).decode("utf-8")
    
    role = data.get("role", "customer")

    user = User(
        name=data["name"],
        email=data["email"],
        password=hashed_pw,
        phone=data.get("phone"),
        address=data.get("address"),
        role=role
    )
    db.session.add(user)
    db.session.commit()

    if role == "farmer":
        farmer_profile = FarmerProfile(
            user_id=user.id,
            farm_name=data.get("farm_name"),
            location=data.get("location"),
            bio=data.get("bio")
        )
        db.session.add(farmer_profile)
        db.session.commit()

    return jsonify({"message": f"User registered successfully as {role}"})

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    user = User.query.filter_by(email=data["email"]).first()

    if user and bcrypt.check_password_hash(user.password, data["password"]):
        session['user_id'] = user.id
        session['role'] = user.role
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user.id,
                "name": user.name,
                "email": user.email,
                "role": user.role
            }
        })

    return jsonify({"error": "Invalid credentials"}), 401

@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop('user_id', None)
    session.pop('role', None)
    return jsonify({"message": "Logged out successfully"})
