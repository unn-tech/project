import os
from app import create_app
from app.extensions import db
from app.models import User, Service

app = create_app()

def bootstrap():
    with app.app_context():
        db.create_all()
        admin_name = os.getenv("BOOTSTRAP_ADMIN_USER", "admin")
        admin_password = os.getenv("BOOTSTRAP_ADMIN_PASSWORD", "Admin123!")
        if not User.query.filter_by(username=admin_name).first():
            user = User(username=admin_name, role="admin")
            user.set_password(admin_password)
            db.session.add(user)
        if Service.query.count() == 0:
            db.session.add_all([
                Service(name="payments-api", owner="Payments", environment="production",
                        description="Payment processing API"),
                Service(name="customer-api", owner="Customer Experience", environment="production",
                        description="Customer-facing API"),
                Service(name="notification-worker", owner="Platform", environment="production",
                        description="Async notification worker")
            ])
        db.session.commit()

if __name__ == "__main__":
    bootstrap()
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
