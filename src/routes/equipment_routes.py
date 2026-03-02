import os
from flask import Blueprint, request, jsonify, session, current_app
from werkzeug.utils import secure_filename
from src.models.equipment import Equipment
from src.models import db

equipment_bp = Blueprint("equipment", __name__)

from src.models.user import User, FarmerProfile

@equipment_bp.route("/api/equipment", methods=["GET"])
def get_equipment():
    query = Equipment.query.filter_by(available=True)
    
    q = request.args.get('q')
    if q:
        query = query.filter(Equipment.name.ilike(f'%{q}%'))
        
    category = request.args.get('category')
    if category:
        query = query.filter_by(category=category)
        
    max_price = request.args.get('max_price')
    if max_price:
        query = query.filter(Equipment.price_per_day <= float(max_price))

    items = query.all()
    result = []
    for i in items:
        profile = FarmerProfile.query.filter_by(user_id=i.farmer_id).first()
        location = profile.location if profile else "Unknown Location"
        farm_name = profile.farm_name if profile else "Local Farmer"
        
        result.append({
            "id": i.id,
            "name": i.name,
            "description": i.description,
            "category": i.category,
            "price_per_day": i.price_per_day,
            "price_per_week": i.price_per_week,
            "price_per_month": i.price_per_month,
            "available_quantity": i.available_quantity,
            "image_url": i.image_url,
            "farmer_id": i.farmer_id,
            "farm_name": farm_name,
            "location": location
        })
    return jsonify(result)

@equipment_bp.route("/api/equipment", methods=["POST"])
def add_equipment():
    # Only allow farmers (in a real app, use auth middleware, but we'll simulate for now)
    
    # Switch from request.json to request.form for multipart/form-data
    data = request.form
    farmer_id = data.get("farmer_id")
    
    if not farmer_id:
        return jsonify({"error": "Farmer ID required"}), 400

    image_url = ""
    # Handle optional image upload
    if 'image' in request.files:
        file = request.files['image']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            # Create a unique filename
            unique_filename = f"{farmer_id}_{filename}"
            upload_folder = os.path.join(current_app.static_folder, 'uploads')
            
            # Ensure directory exists
            os.makedirs(upload_folder, exist_ok=True)
            
            file_path = os.path.join(upload_folder, unique_filename)
            file.save(file_path)
            # Store the relative URL path 
            image_url = f"/static/uploads/{unique_filename}"

    new_equipment = Equipment(
        farmer_id=farmer_id,
        name=data.get("name"),
        description=data.get("description", ""),
        category=data.get("category", ""),
        image_url=image_url,
        price_per_day=float(data.get("price_per_day", 0)),
        available_quantity=int(data.get("available_quantity", 1))
    )
    
    db.session.add(new_equipment)
    db.session.commit()
    
    return jsonify({"message": "Equipment added successfully", "id": new_equipment.id, "image_url": image_url}), 201
