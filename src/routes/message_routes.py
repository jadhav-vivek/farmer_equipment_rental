from flask import Blueprint, request, jsonify, session
from sqlalchemy import or_, and_
from src.models.message import Message
from src.models.user import User
from src.models import db

message_bp = Blueprint("messages", __name__)

@message_bp.route("/api/messages/<int:other_user_id>", methods=["GET"])
def get_messages(other_user_id):
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    current_user_id = session["user_id"]
    
    # Fetch conversation between current_user and other_user
    messages = Message.query.filter(
        or_(
            and_(Message.sender_id == current_user_id, Message.receiver_id == other_user_id),
            and_(Message.sender_id == other_user_id, Message.receiver_id == current_user_id)
        )
    ).order_by(Message.created_at.asc()).all()
    
    result = []
    for m in messages:
        result.append({
            "id": m.id,
            "sender_id": m.sender_id,
            "receiver_id": m.receiver_id,
            "content": m.content,
            "created_at": m.created_at.strftime("%I:%M %p"),
            "is_mine": m.sender_id == current_user_id
        })
        
    return jsonify(result)

@message_bp.route("/api/messages", methods=["POST"])
def send_message():
    if "user_id" not in session:
        return jsonify({"error": "Unauthorized"}), 401
        
    data = request.json
    receiver_id = data.get("receiver_id")
    content = data.get("content")
    equipment_id = data.get("equipment_id")
    
    if not receiver_id or not content:
        return jsonify({"error": "Missing data"}), 400
        
    new_message = Message(
        sender_id=session["user_id"],
        receiver_id=receiver_id,
        equipment_id=equipment_id,
        content=content
    )
    
    db.session.add(new_message)
    db.session.commit()
    
    return jsonify({"message": "Message sent", "id": new_message.id}), 201
