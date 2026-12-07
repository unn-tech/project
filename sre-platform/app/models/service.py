from app.extensions import db

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    owner = db.Column(db.String(120), default="SRE")
    environment = db.Column(db.String(40), default="development")
    status = db.Column(db.String(30), default="operational")
    description = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {k: getattr(self, k) for k in
                ("id", "name", "owner", "environment", "status", "description")}
