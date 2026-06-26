import os
from flask import Flask
from auth import auth_bp, bcrypt
from config import Config
from models import db
from routes.dashboard import dashboard_bp
from routes.employees import employees_bp
from routes.payroll import payroll_bp
from routes.leaves import leaves_bp
from seed import seed_initial_data


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)

    if not app.config.get("SECRET_KEY") or not app.config.get("JWT_SECRET"):
        raise RuntimeError("SECRET_KEY and JWT_SECRET must be set in environment variables")

    os.makedirs(os.path.join(app.root_path, "data"), exist_ok=True)

    db.init_app(app)
    bcrypt.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(employees_bp)
    app.register_blueprint(payroll_bp)
    app.register_blueprint(leaves_bp)

    with app.app_context():
        db.create_all()
        seed_initial_data()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=8080, debug=False)

