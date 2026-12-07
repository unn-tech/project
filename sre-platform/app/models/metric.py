from app.extensions import db

class Metric(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(40), nullable=False, index=True)
    value = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), default="%")
    recorded_at = db.Column(db.DateTime, server_default=db.func.now(), index=True)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "value": self.value,
                "unit": self.unit,
                "recorded_at": self.recorded_at.isoformat() if self.recorded_at else None}
