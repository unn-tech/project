from flask import Blueprint, jsonify, render_template
from flask_jwt_extended import jwt_required
from sqlalchemy import func
from app.extensions import db, cache
from app.models import Incident, Service, Alert, Metric

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.get("")
def dashboard_page():
    return render_template("dashboard.html")

@dashboard_bp.get("/summary")
@jwt_required()
def summary():
    cached = cache.get("dashboard_summary")
    if cached:
        return jsonify(cached)
    result = {
        "total_incidents": Incident.query.count(),
        "open_incidents": Incident.query.filter(Incident.status != "resolved").count(),
        "sev1_incidents": Incident.query.filter_by(severity="SEV1").filter(Incident.status != "resolved").count(),
        "services": Service.query.count(),
        "operational_services": Service.query.filter_by(status="operational").count(),
        "enabled_alerts": Alert.query.filter_by(enabled=True).count(),
        "latest_metrics": {}
    }
    for name in ("cpu", "memory", "disk"):
        metric = Metric.query.filter_by(name=name).order_by(Metric.recorded_at.desc()).first()
        result["latest_metrics"][name] = metric.value if metric else None
    cache.set("dashboard_summary", result, timeout=10)
    return jsonify(result)
