from datetime import datetime, timezone, timedelta
import random
import shutil
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Metric
from app.routes.alerts import evaluate_alerts
from app.utils import roles_required

metrics_bp = Blueprint("metrics", __name__)

def collect_current():
    # Synthetic CPU/memory values keep this endpoint portable in containers.
    # Replace with psutil-based host metrics or Prometheus exporters for real monitoring.
    values = {
        "cpu": round(random.uniform(8, 94), 2),
        "memory": round(random.uniform(25, 92), 2),
        "disk": round(shutil.disk_usage("/").used / shutil.disk_usage("/").total * 100, 2)
    }
    for name, value in values.items():
        db.session.add(Metric(name=name, value=value, unit="%"))
        evaluate_alerts(name, value)
    db.session.commit()
    return values

@metrics_bp.post("/collect")
@roles_required("admin", "sre")
def collect():
    return jsonify({"metrics": collect_current()})

@metrics_bp.get("/latest")
@jwt_required()
def latest():
    result = {}
    for name in ("cpu", "memory", "disk"):
        item = Metric.query.filter_by(name=name).order_by(Metric.recorded_at.desc()).first()
        result[name] = item.to_dict() if item else None
    return jsonify({"metrics": result})

@metrics_bp.get("/history")
@jwt_required()
def history():
    name = request.args.get("name", "cpu")
    if name not in ("cpu", "memory", "disk"):
        return jsonify({"error": "name must be cpu, memory or disk"}), 400
    since = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(hours=24)
    items = Metric.query.filter(Metric.name == name, Metric.recorded_at >= since)\
                        .order_by(Metric.recorded_at.asc()).limit(500).all()
    return jsonify({"history": [x.to_dict() for x in items]})
