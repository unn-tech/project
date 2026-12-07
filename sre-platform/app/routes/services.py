from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Service
from app.utils import json_body, roles_required

services_bp = Blueprint("services", __name__)

@services_bp.get("")
@jwt_required()
def list_services():
    return jsonify({"services": [x.to_dict() for x in Service.query.order_by(Service.name).all()]})

@services_bp.post("")
@roles_required("admin", "sre")
def create_service():
    data = json_body()
    if not data.get("name"):
        return jsonify({"error": "name is required"}), 400
    if Service.query.filter_by(name=data["name"]).first():
        return jsonify({"error": "service already exists"}), 409
    item = Service(name=data["name"], owner=data.get("owner", "SRE"),
                   environment=data.get("environment", "development"),
                   description=data.get("description", ""))
    db.session.add(item)
    db.session.commit()
    return jsonify({"service": item.to_dict()}), 201

@services_bp.patch("/<int:service_id>")
@roles_required("admin", "sre")
def update_service(service_id):
    item = db.session.get(Service, service_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = json_body()
    for field in ("owner", "environment", "status", "description"):
        if field in data:
            setattr(item, field, data[field])
    db.session.commit()
    return jsonify({"service": item.to_dict()})
