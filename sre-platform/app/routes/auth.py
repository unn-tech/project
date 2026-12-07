from flask import Blueprint, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.extensions import db
from app.models import User
from app.utils import json_body

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/register")
def register():
    data = json_body()
    username, password = data.get("username"), data.get("password")
    if not username or not password or len(password) < 8:
        return jsonify({"error": "username and password (8+ characters) required"}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "username already exists"}), 409
    # Public registration always creates a viewer; promote users manually in the database.
    user = User(username=username, role="viewer")
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return jsonify({"user": user.to_dict()}), 201

@auth_bp.post("/login")
def login():
    data = json_body()
    user = User.query.filter_by(username=data.get("username", "")).first()
    if not user or not user.check_password(data.get("password", "")):
        return jsonify({"error": "Invalid username or password"}), 401
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "user": user.to_dict()})

@auth_bp.get("/me")
@jwt_required()
def me():
    user = db.session.get(User, int(get_jwt_identity()))
    return jsonify({"user": user.to_dict()}) if user else (jsonify({"error": "User not found"}), 404)
