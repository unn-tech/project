from datetime import datetime, timezone
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Alert
from app.utils import json_body, roles_required

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.get("")
@jwt_required()
def list_alerts():
    return jsonify({"alerts": [a.to_dict() for a in Alert.query.order_by(Alert.id.desc()).all()]})

@alerts_bp.post("")
@roles_required("admin", "sre")
def create_alert():
    data = json_body()
    required = ("name", "metric", "threshold")
    if any(k not in data for k in required):
        return jsonify({"error": "name, metric and threshold are required"}), 400
    if data["metric"] not in ("cpu", "memory", "disk"):
        return jsonify({"error": "metric must be cpu, memory or disk"}), 400
    if data.get("operator", ">") not in (">", ">=", "<", "<="):
        return jsonify({"error": "invalid operator"}), 400
    item = Alert(name=data["name"], metric=data["metric"],
                 threshold=float(data["threshold"]), operator=data.get("operator", ">"),
                 severity=data.get("severity", "SEV3"))
    db.session.add(item)
    db.session.commit()
    return jsonify({"alert": item.to_dict()}), 201

@alerts_bp.patch("/<int:alert_id>")
@roles_required("admin", "sre")
def update_alert(alert_id):
    item = db.session.get(Alert, alert_id)
    if not item:
        return jsonify({"error": "Not found"}), 404
    data = json_body()
    if "enabled" in data:
        item.enabled = bool(data["enabled"])
    db.session.commit()
    return jsonify({"alert": item.to_dict()})

def evaluate_alerts(metric_name, value):
    for alert in Alert.query.filter_by(metric=metric_name, enabled=True).all():
        triggered = {">": value > alert.threshold, ">=": value >= alert.threshold,
                     "<": value < alert.threshold, "<=": value <= alert.threshold}[alert.operator]
        if triggered:
            alert.last_triggered_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.session.commit()
