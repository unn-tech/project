from app.extensions import db

class Alert(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    metric = db.Column(db.String(40), nullable=False)
    operator = db.Column(db.String(5), default=">")
    threshold = db.Column(db.Float, nullable=False)
    severity = db.Column(db.String(20), default="SEV3")
    enabled = db.Column(db.Boolean, default=True)
    last_triggered_at = db.Column(db.DateTime, nullable=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "metric": self.metric,
                "operator": self.operator, "threshold": self.threshold,
                "severity": self.severity, "enabled": self.enabled,
                "last_triggered_at": self.last_triggered_at.isoformat()
                if self.last_triggered_at else None}
