from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate, jwt, cache
from .routes.auth import auth_bp
from .routes.dashboard import dashboard_bp
from .routes.incidents import incidents_bp
from .routes.services import services_bp
from .routes.alerts import alerts_bp
from .routes.metrics import metrics_bp
from .models import User, Service, Incident, Alert, Metric

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cache.init_app(app)

    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(dashboard_bp, url_prefix="/api/dashboard")
    app.register_blueprint(incidents_bp, url_prefix="/api/incidents")
    app.register_blueprint(services_bp, url_prefix="/api/services")
    app.register_blueprint(alerts_bp, url_prefix="/api/alerts")
    app.register_blueprint(metrics_bp, url_prefix="/api/metrics")

    @app.get("/")
    def index():
        return jsonify({
            "name": "SRE Operations Platform",
            "version": app.config["APP_VERSION"],
            "docs": "/api/health"
        })

    @app.get("/api/health")
    def health():
        db_ok = False
        redis_ok = False
        try:
            db.session.execute(db.text("SELECT 1"))
            db_ok = True
        except Exception:
            db.session.rollback()
        try:
            cache.set("healthcheck", "ok", timeout=5)
            redis_ok = cache.get("healthcheck") == "ok"
        except Exception:
            pass
        status = 200 if db_ok and redis_ok else 503
        return jsonify({"status": "healthy" if status == 200 else "degraded",
                        "checks": {"database": db_ok, "redis": redis_ok}}), status

    @app.get("/api/ready")
    def ready():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"ready": True}), 200
        except Exception:
            db.session.rollback()
            return jsonify({"ready": False}), 503

    @app.errorhandler(404)
    def not_found(_):
        return jsonify({"error": "Not found"}), 404

    @app.errorhandler(500)
    def server_error(_):
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

    return app
