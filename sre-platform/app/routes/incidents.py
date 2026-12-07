from datetime import datetime, timezone
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models import Incident, Service
from app.utils import json_body, roles_required

incidents_bp = Blueprint("incidents", __name__)
VALID_SEVERITIES = {"SEV1", "SEV2", "SEV3", "SEV4"}
VALID_STATUSES = {"open", "investigating", "mitigated", "resolved"}

@incidents_bp.get("")
@jwt_required()
def list_incidents():
    query = Incident.query
    if request.args.get("status"):
        query = query.filter_by(status=request.args["status"])
    if request.args.get("severity"):
        query = query.filter_by(severity=request.args["severity"])
    items = query.order_by(Incident.created_at.desc()).limit(200).all()
    return jsonify({"incidents": [x.to_dict() for x in items]})

@incidents_bp.post("")
@jwt_required()
def create_incident():
    data = json_body()
    if not data.get("title"):
        return jsonify({"error": "title is required"}), 400
    severity = data.get("severity", "SEV3").upper()
    if severity not in VALID_SEVERITIES:
        return jsonify({"error": "severity must be SEV1, SEV2, SEV3 or SEV4"}), 400
    service_id = data.get("service_id")
    if service_id and not db.session.get(Service, service_id):
        return jsonify({"error": "service_id does not exist"}), 400
    item = Incident(title=data["title"], description=data.get("description", ""),
                    severity=severity, assignee=data.get("assignee", "Unassigned"),
                    service_id=service_id, created_by=get_jwt_identity())
    db.session.add(item)
    db.session.commit()
    return jsonify({"incident": item.to_dict()}), 201

@incidents_bp.get("/<int:incident_id>")
@jwt_required()
def get_incident(incident_id):
    item = db.session.get(Incident, incident_id)
    return jsonify({"incident": item.to_dict()}) if item else (jsonify({"error": "Not found"}), 404)

@incidents_bp.patch("/<int:incident_id>")
@jwt_required()
def update_incident(incident_id):
    item = db.session.get(Incident, incident_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = json_body()
    if "severity" in data:
        severity = data["severity"].upper()
        if severity not in VALID_SEVERITIES:
            return jsonify({"error": "Invalid severity"}), 400
        item.severity = severity
    if "status" in data:
        if data["status"] not in VALID_STATUSES:
            return jsonify({"error": "Invalid status"}), 400
        item.status = data["status"]
        item.resolved_at = datetime.now(timezone.utc).replace(tzinfo=None) if item.status == "resolved" else None
    for field in ("title", "description", "assignee"):
        if field in data:
            setattr(item, field, data[field])
    db.session.commit()
    return jsonify({"incident": item.to_dict()})

@incidents_bp.delete("/<int:incident_id>")
@roles_required("admin", "sre")
def delete_incident(incident_id):
    item = db.session.get(Incident, incident_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    db.session.delete(item)
    db.session.commit()
    return jsonify({"deleted": incident_id})
