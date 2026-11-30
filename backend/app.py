"""Flask application factory and REST API entrypoint."""

from __future__ import annotations

import os

from flask import Flask, jsonify
from flask_cors import CORS

from config import Config, resolve_secret_key
from database.db import close_db, init_schema
from init_db import seed_demo_user
from routes.advisor_routes import advisor_bp
from routes.auth_routes import auth_bp
from routes.profile_routes import profile_bp
from routes.report_routes import report_bp
from routes.tax_routes import tax_bp
from services.ai_advisor_service import get_ai_connection_status


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    # Validate JWT signing secret (fail-closed in production; ephemeral CSPRNG fallback only in dev)
    app.config["SECRET_KEY"] = resolve_secret_key(
        app.config.get("SECRET_KEY"),
        app.config.get("FLASK_ENV", "development"),
        testing=bool(app.config.get("TESTING")),
    )

    CORS(
        app,
        resources={r"/api/*": {"origins": app.config["CORS_ORIGINS"]}},
        supports_credentials=True,
    )

    app.teardown_appcontext(close_db)

    # Ensure database schema exists; seed optional demo user unless disabled in tests
    init_schema(app.config["DATABASE_PATH"])
    if not app.config.get("TESTING"):
        seed_demo_user(app.config["DATABASE_PATH"])

    app.register_blueprint(auth_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(tax_bp)
    app.register_blueprint(advisor_bp)
    app.register_blueprint(report_bp)

    @app.get("/api/health")
    def health():
        return (
            jsonify(
                {
                    "status": "ok",
                    "service": "Tax Saving Assistant API",
                    "ai": get_ai_connection_status(),
                }
            ),
            200,
        )

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Endpoint not found."}), 404

    @app.errorhandler(500)
    def server_error(_err):
        return jsonify({"error": "Internal server error."}), 500

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.getenv("FLASK_DEBUG", "1") == "1")
