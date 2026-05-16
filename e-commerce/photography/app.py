import os

from flask import Flask, jsonify

from database import init_db

from routes.auth import auth_bp
from routes.bookings import bookings_bp
from routes.packages import packages_bp
from routes.testimonials import testimonials_bp
from routes.users import users_bp


def create_app():
    app = Flask(__name__)

    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY",
        "dev-secret-key"
    )

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(packages_bp)
    app.register_blueprint(bookings_bp)
    app.register_blueprint(testimonials_bp)

    # Error handlers
    @app.errorhandler(404)
    def not_found(_):
        return jsonify({
            "success": False,
            "error": "Endpoint not found.",
            "code": 404,
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(_):
        return jsonify({
            "success": False,
            "error": "Method not allowed.",
            "code": 405,
        }), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({
            "success": False,
            "error": str(e),
            "code": 500,
        }), 500

    @app.get("/")
    @app.get("/api")
    def health():
        return jsonify({
            "success": True,
            "name": "LensLux Photography API",
            "status": "running",
            "version": "1.0.0",
        })

    return app


if __name__ == "__main__":
    init_db()

    app = create_app()

    debug = os.environ.get("FLASK_DEBUG", "true").lower() == "true"

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=debug,
    )