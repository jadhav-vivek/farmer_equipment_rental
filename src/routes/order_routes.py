import os
from flask import Blueprint, request, jsonify
from datetime import datetime
from src.models.order import Order
from src.models.payment import Payment
from src.models.equipment import Equipment
from src.models.user import User
from src.models.message import Message
from src.models import db

order_bp = Blueprint("order", __name__)

@order_bp.route("/api/rent", methods=["POST"])
def rent_equipment():
    data = request.json
    
    user_id = data.get("user_id")
    equipment_id = data.get("equipment_id")
    rental_start = datetime.strptime(data.get("rental_start_date"), "%Y-%m-%d")
    rental_end = datetime.strptime(data.get("rental_end_date"), "%Y-%m-%d")
    
    days = (rental_end - rental_start).days
    if days <= 0:
        return jsonify({"error": "Invalid rental period"}), 400

    equipment = Equipment.query.get(equipment_id)
    if not equipment or not equipment.available or equipment.available_quantity <= 0:
        return jsonify({"error": "Equipment unavailable"}), 400

    # Calculate multi-tiered pricing
    total = 0
    if days >= 30 and equipment.price_per_month:
        months = days // 30
        remainder = days % 30
        total = (months * equipment.price_per_month) + (remainder * equipment.price_per_day)
    elif days >= 7 and equipment.price_per_week:
        weeks = days // 7
        remainder = days % 7
        total = (weeks * equipment.price_per_week) + (remainder * equipment.price_per_day)
    else:
        total = days * equipment.price_per_day

    pickup_time = data.get("pickup_time", "10:00 AM")
    pickup_location = data.get("pickup_location", "Farm Location")

    order = Order(
        user_id=user_id,
        equipment_id=equipment_id,
        rental_start_date=rental_start,
        rental_end_date=rental_end,
        pickup_location=pickup_location,
        pickup_time=pickup_time,
        total_amount=total,
        status="Pending"
    )

    db.session.add(order)
    
    # Decrease quantity
    equipment.available_quantity -= 1
    if equipment.available_quantity == 0:
        equipment.available = False
        
    db.session.commit()

    # Send Internal Notifications
    customer = User.query.get(user_id)
    farmer = User.query.get(equipment.farmer_id)

    # Get explicitly provided mobile and location from checkout form
    customer_mobile = data.get("customer_mobile") or (customer.phone if customer else None)
    customer_location = data.get("customer_location") or pickup_location
    customer_name = customer.name if customer else "Customer"

    if customer and farmer:
        # Message to Customer from Farmer
        cust_msg = (
            f"Hello {customer_name}, your order (ID: {order.id}) for "
            f"'{equipment.name}' is confirmed.\n"
            f"Your Location: {customer_location}\n"
            f"Pickup Location: {pickup_location}\n"
            f"Pickup Time: {pickup_time}"
        )
        msg_to_customer = Message(
            sender_id=farmer.id,
            receiver_id=customer.id,
            equipment_id=equipment.id,
            content=cust_msg
        )
        db.session.add(msg_to_customer)

        # Message to Farmer from Customer
        farm_msg = (
            f"Hello {farmer.name}, new order (ID: {order.id}) received for "
            f"your equipment '{equipment.name}'.\n"
            f"Customer Location: {customer_location}\n"
            f"Customer Mobile: {customer_mobile}\n"
            f"Pickup Location: {pickup_location}\n"
            f"Pickup Time: {pickup_time}"
        )
        msg_to_farmer = Message(
            sender_id=customer.id,
            receiver_id=farmer.id,
            equipment_id=equipment.id,
            content=farm_msg
        )
        db.session.add(msg_to_farmer)
        
        db.session.commit()

    return jsonify({
        "message": "Order created",
        "order_id": order.id,
        "total": total
    }), 201

@order_bp.route("/api/pay", methods=["POST"])
def process_payment():
    data = request.json
    order_id = data.get("order_id")
    amount = data.get("amount")
    method = data.get("payment_method")

    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404

    payment = Payment(
        order_id=order.id,
        amount=amount,
        payment_method=method,
        transaction_id=f"TXN-{order_id}-{int(datetime.utcnow().timestamp())}",
        status="Paid"
    )
    
    order.status = "Active"
    
    db.session.add(payment)
    db.session.commit()
    
    return jsonify({
        "message": "Payment successful",
        "transaction_id": payment.transaction_id
    })

@order_bp.route("/api/order/<int:order_id>/approve", methods=["POST"])
def approve_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
        
    order.status = "Active"
    db.session.commit()
    return jsonify({"message": "Order approved"})

@order_bp.route("/api/order/<int:order_id>/deny", methods=["POST"])
def deny_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return jsonify({"error": "Order not found"}), 404
        
    order.status = "Denied"
    
    # Restock equipment
    equipment = Equipment.query.get(order.equipment_id)
    if equipment:
        equipment.available_quantity += 1
        equipment.available = True
        
    db.session.commit()
    return jsonify({"message": "Order denied"})
