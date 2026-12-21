"""Hospital Management System - application entry point.

Run:  python app.py      (after running  python seed.py  once)
"""
import os
from datetime import timedelta

from flask import Flask, g, redirect, render_template, url_for

import admin
import appointments
import auth
import db
import doctor
import patient
import reception
import security


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        DATABASE=os.environ.get("DATABASE") or os.path.join(app.instance_path, "hms.sqlite"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
        PERMANENT_SESSION_LIFETIME=timedelta(minutes=30),
    )
    if test_config:
        app.config.update(test_config)
    if os.environ.get("APP_ENV") == "production" and app.config["SECRET_KEY"] == "dev-only-change-me":
        raise RuntimeError("Set SECRET_KEY before running in production.")
    os.makedirs(app.instance_path, exist_ok=True)

    db.init_app(app)
    security.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(patient.bp)
    app.register_blueprint(appointments.bp)
    app.register_blueprint(doctor.bp)
    app.register_blueprint(reception.bp)
    app.register_blueprint(admin.bp)

    @app.route("/")
    def index():
        if g.user is None:
            return redirect(url_for("auth.login"))
        return redirect(url_for(auth.HOME[g.user["role"]]))

    @app.route("/staff")
    @auth.login_required
    def staff_home():
        if g.user["role"] in auth.HOME and auth.HOME[g.user["role"]] != "staff_home":
            return redirect(url_for(auth.HOME[g.user["role"]]))
        return render_template("staff_home.html")

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(debug=True)