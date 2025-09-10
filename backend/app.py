# app.py
import os
import json
from datetime import timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity, get_jwt
)
from passlib.hash import bcrypt
from pydantic import BaseModel, ValidationError
from joblib import load
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, User, Complaint
from sqlalchemy.exc import IntegrityError

# CONFIG
DB_PATH = os.getenv("DB_PATH", "sqlite:///database.db")
JWT_SECRET = os.getenv("JWT_SECRET", "super-secret-change-this")
MODEL_PATH = os.getenv("MODEL_PATH", "models/complaint_classifier.joblib")
INVENTORY_JSON = os.path.join(os.path.dirname(__file__), "hospital_inventory.json")

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = JWT_SECRET
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(days=1)

CORS(app, supports_credentials=True)
jwt = JWTManager(app)

# DB setup
engine = create_engine(DB_PATH, echo=False, future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, future=True)
Base.metadata.create_all(bind=engine)

# Load model
classifier = None
if os.path.exists(MODEL_PATH):
    try:
        classifier = load(MODEL_PATH)
        print("Loaded classifier:", MODEL_PATH)
    except Exception as e:
        print("Failed to load classifier:", e)
else:
    print("Model not found at", MODEL_PATH, "- complaints will be uncategorized.")

# Pydantic input model
class ComplaintIn(BaseModel):
    text: str

class RegisterIn(BaseModel):
    username: str
    password: str
    role: str = "user"

# UTIL
def get_user_role(username: str):
    with SessionLocal() as s:
        user = s.query(User).filter_by(username=username).first()
        return user.role if user else None

def is_admin_from_jwt():
    # Returns True if JWT identity's role is admin
    identity = get_jwt_identity()
    if not identity:
        return False
    with SessionLocal() as s:
        user = s.query(User).filter_by(username=identity).first()
        return user and user.role == "admin"

# ROUTES

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    try:
        obj = RegisterIn(**data)
    except ValidationError as e:
        return {"error": e.errors()}, 400

    hashed = bcrypt.hash(obj.password)
    with SessionLocal() as s:
        user = User(username=obj.username, password_hash=hashed, role=obj.role)
        s.add(user)
        try:
            s.commit()
        except IntegrityError:
            s.rollback()
            return {"error": "username already exists"}, 400
    return {"msg": "user created"}, 201

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return {"error": "username and password required"}, 400
    with SessionLocal() as s:
        user = s.query(User).filter_by(username=username).first()
        if not user or not bcrypt.verify(password, user.password_hash):
            return {"error": "invalid credentials"}, 401
        access_token = create_access_token(identity=username)
        return {"access_token": access_token, "role": user.role}, 200

@app.route("/api/inventory", methods=["GET"])
def get_inventory():
    # Serve hospital_inventory.json if present
    if os.path.exists(INVENTORY_JSON):
        with open(INVENTORY_JSON, "r") as f:
            data = json.load(f)
        # normalize fields for frontend expectation
        normalized = []
        for it in data:
            normalized.append({
                "name": it.get("name"),
                "category": it.get("category"),
                "current_stock": it.get("current_stock", 0)
            })
        return jsonify(normalized)
    return jsonify([])

@app.route("/api/complaints", methods=["POST"])
def add_complaint():
    try:
        req = request.get_json() or {}
        parsed = ComplaintIn(**req)
    except ValidationError as e:
        return {"error": e.errors()}, 400

    text = parsed.text.strip()
    category = None
    if classifier:
        try:
            category = classifier.predict([text])[0]
        except Exception as e:
            print("Classification error:", e)
            category = None

    comp = Complaint(text=text, category=category or "Other")

    with SessionLocal() as s:
        s.add(comp)
        s.commit()
        s.refresh(comp)
        result = {
            "id": comp.id,
            "text": comp.text,
            "category": comp.category,
            "status": comp.status,
            "priority": comp.priority,
            "assigned_to": comp.assigned_to,
            "created_at": comp.created_at.isoformat()
        }
        return jsonify(result), 201

@app.route("/api/complaints", methods=["GET"])
@jwt_required(optional=True)
def list_complaints():
    # If a non-admin JWT is provided, we still show complaints (read-only).
    with SessionLocal() as s:
        comps = s.query(Complaint).order_by(Complaint.created_at.desc()).all()
        out = []
        for c in comps:
            out.append({
                "id": c.id,
                "text": c.text,
                "category": c.category,
                "status": c.status,
                "priority": c.priority,
                "assigned_to": c.assigned_to,
                "created_at": c.created_at.isoformat()
            })
        return jsonify(out)

@app.route("/api/complaints/<int:cid>", methods=["PATCH"])
@jwt_required()
def update_complaint(cid):
    # Only admin can update complaint status/priority/assigned_to
    identity = get_jwt_identity()
    with SessionLocal() as s:
        user = s.query(User).filter_by(username=identity).first()
        if not user or user.role != "admin":
            return {"error": "admin access required"}, 403

        comp = s.query(Complaint).filter_by(id=cid).first()
        if not comp:
            return {"error": "not found"}, 404

        data = request.get_json() or {}
        allowed = ["status", "priority", "assigned_to", "category"]
        changed = False
        for key in allowed:
            if key in data:
                setattr(comp, key, data[key])
                changed = True
        if changed:
            s.add(comp)
            s.commit()
        return {"msg": "updated"}, 200

# helper: create default admin if none exist
def ensure_admin():
    with SessionLocal() as s:
        admin = s.query(User).filter_by(role="admin").first()
        if not admin:
            # create default admin
            default_user = User(username="admin", password_hash=bcrypt.hash("adminpass"), role="admin")
            s.add(default_user)
            try:
                s.commit()
                print("Created default admin -> username: admin password: adminpass")
            except Exception:
                s.rollback()

if __name__ == "__main__":
    ensure_admin()
    app.run(host="0.0.0.0", port=5000, debug=True)
