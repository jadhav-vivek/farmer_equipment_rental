from flask import Blueprint, render_template, session

ui_bp = Blueprint("ui", __name__)

@ui_bp.route("/")
def index():
    return render_template("index.html")

@ui_bp.route("/login")
def login():
    return render_template("login.html")

@ui_bp.route("/register")
def register():
    return render_template("register.html")

@ui_bp.route("/browse")
def browse():
    return render_template("browse.html")

from src.models.order import Order
from src.models.equipment import Equipment

@ui_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return render_template("login.html")
        
    user_id = session['user_id']
    role = session.get('role')
    
    orders_placed = Order.query.filter_by(user_id=user_id).all()
    orders_received = Order.query.join(Equipment).filter(Equipment.farmer_id == user_id).all()
    
    # Calculate Farmer Stats
    total_earnings = 0
    active_rentals = 0
    pending_requests = 0
    
    if role == 'farmer':
        for o in orders_received:
            if o.status == 'Paid' or o.status == 'Active':
                total_earnings += o.total_amount
                active_rentals += 1
            elif o.status == 'Pending':
                pending_requests += 1
    
    all_orders = {o.id: o for o in orders_placed + orders_received}.values()
    orders = sorted(all_orders, key=lambda x: x.created_at, reverse=True)
        
    # We need to enrich orders with equipment data
    order_data = []
    
    from src.models.user import User, FarmerProfile
    
    for o in orders:
        eq = Equipment.query.get(o.equipment_id)
        if eq:
            farmer_profile = FarmerProfile.query.filter_by(user_id=eq.farmer_id).first()
            farmer_user = User.query.get(eq.farmer_id)
        else:
            farmer_profile = None
            farmer_user = None
            
        order_data.append({
            "id": o.id,
            "equipment_name": eq.name if eq else "Unknown",
            "farmer_name": farmer_profile.farm_name if farmer_profile else (farmer_user.name if farmer_user else "Unknown"),
            "farmer_phone": farmer_user.phone if farmer_user else "N/A",
            "pickup_location": o.pickup_location or (farmer_profile.location if farmer_profile else "N/A"),
            "pickup_time": o.pickup_time or "N/A",
            "start": o.rental_start_date.strftime("%b %d, %Y"),
            "end": o.rental_end_date.strftime("%b %d, %Y"),
            "amount": o.total_amount,
            "status": o.status
        })

    return render_template("dashboard.html", 
                           orders=order_data, 
                           total_earnings=total_earnings, 
                           active_rentals=active_rentals, 
                           pending_requests=pending_requests)

@ui_bp.route("/checkout")
def checkout():
    if "user_id" not in session:
        return render_template("login.html")
    return render_template("checkout.html")

@ui_bp.route("/add-equipment")
def add_equipment():
    if "user_id" not in session:
        return render_template("login.html")
    return render_template("add_equipment.html")

@ui_bp.route("/messages")
def messages():
    if "user_id" not in session:
        return render_template("login.html")
        
    user_id = session['user_id']
    
    # Simple way to get all distinct users this user has messaged or been messaged by
    from src.models.message import Message
    from src.models.user import User
    from sqlalchemy import or_
    
    msgs = Message.query.filter(or_(Message.sender_id == user_id, Message.receiver_id == user_id)).all()
    
    contact_ids = set()
    for m in msgs:
        contact_ids.add(m.sender_id)
        contact_ids.add(m.receiver_id)
        
    if user_id in contact_ids:
        contact_ids.remove(user_id)
        
    conversations = []
    for cid in contact_ids:
        u = User.query.get(cid)
        if u:
            conversations.append({"user_id": u.id, "user_name": u.name})
            
    return render_template("messages.html", conversations=conversations)
