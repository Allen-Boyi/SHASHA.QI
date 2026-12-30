import os
from flask import Flask, request
from flask_cors import CORS

from botusers import botusers_bp
from config import Config
from dashboardusers import dashboardusers_bp
from dbmanager import dbmanager_bp
from library import library_bp
from models import db
from resource_edit_route import register_edit_route
from sync_drive_resources import register_sync_route
from whatsapp_community_bp import community_bp

app = Flask(__name__)
app.config.from_object(Config)

# Ensure SSL engine options are present even if Config is subclassed/overridden
ca_path = "/etc/secrets/isrgrootx1.pem"
engine_opts = dict(app.config.get("SQLALCHEMY_ENGINE_OPTIONS") or {})
connect_args = dict(engine_opts.get("connect_args") or {})
if os.path.exists(ca_path):
    connect_args["ssl"] = {"ca": ca_path}

app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    **engine_opts,
    "connect_args": connect_args,
    "pool_pre_ping": True,
    "pool_recycle": 280,
}

# Override session cookie settings for cross-site HTTPS
app.config["SESSION_COOKIE_SAMESITE"] = "None"
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_HTTPONLY"] = True

print("SAMESITE value:", repr(app.config.get("SESSION_COOKIE_SAMESITE")))
print("SECURE value:", repr(app.config.get("SESSION_COOKIE_SECURE")))

db.init_app(app)

register_sync_route(library_bp)
register_edit_route(library_bp)

app.register_blueprint(library_bp)
app.register_blueprint(dashboardusers_bp)
app.register_blueprint(botusers_bp)
app.register_blueprint(dbmanager_bp)
app.register_blueprint(community_bp)

dashboard_origins = [
    "https://34b37de8-8bc4-4b03-995e-76ec52c594d1.lovableproject.com",
    "https://id-preview--34b37de8-8bc4-4b03-995e-76ec52c594d1.lovable.app",
]

allowed_origins = [
    origin for origin in [
        Config.WEBSITE_URL,
        f"{Config.WEBSITE_URL}/" if Config.WEBSITE_URL else None,
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        *dashboard_origins,
    ] if origin
]


# Must stay ABOVE CORS(app, ...): Flask then runs it after flask-cors,
# so it can override the "*" rules for the dashboard only.
@app.after_request
def allow_dashboard_cookies(response):
    origin = request.headers.get("Origin")
    if origin in dashboard_origins:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
    response.vary.add("Origin")
    return response


CORS(app, resources={
    r"/api/resources": {"origins": "*"},
    r"/api/resources/view": {"origins": "*"},
    r"/api/resources/download": {"origins": "*"},
    r"/api/resources/share": {"origins": "*"},
    r"/*": {"origins": allowed_origins, "supports_credentials": True},
})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
