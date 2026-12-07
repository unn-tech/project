from app.extensions import db

class Incident(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default="")
    severity = db.Column(db.String(20), default="SEV3")
    status = db.Column(db.String(30), default="open")
    assignee = db.Column(db.String(80), default="Unassigned")
    service_id = db.Column(db.Integer, db.ForeignKey("service.id"), nullable=True)
    created_by = db.Column(db.String(80), default="system")
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    updated_at = db.Column(db.DateTime, server_default=db.func.now(), onupdate=db.func.now())
    resolved_at = db.Column(db.DateTime, nullable=True)
    service = db.relationship("Service", backref="incidents")

    def to_dict(self):
        return {
            "id": self.id, "title": self.title, "description": self.description,
            "severity": self.severity, "status": self.status, "assignee": self.assignee,
            "service_id": self.service_id,
            "service": self.service.name if self.service else None,
            "created_by": self.created_by,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "resolved_at": self.resolved_at.isoformat() if self.resolved_at else None
        }
