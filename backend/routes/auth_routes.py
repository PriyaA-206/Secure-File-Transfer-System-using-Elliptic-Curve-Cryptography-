from flask import Blueprint, request, jsonify
from database import SessionLocal
from models import User
from crypto_utils import generate_ecc_keys, serialize_private_key, serialize_public_key
import bcrypt


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    db = SessionLocal()
    data = request.json

    username = data["username"]
    email = data["email"]
    password = data["password"]

    if db.query(User).filter(User.username == username).first():
        return jsonify({"error": "User exists"}), 400

    pw_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

    private_key, public_key = generate_ecc_keys()
    priv = serialize_private_key(private_key)
    pub = serialize_public_key(public_key)

    new = User(
        username=username,
        email=email,
        password_hash=pw_hash,
        public_key=pub,
        enc_private_key=priv,
        private_key_nonce=b"localnonce",
    )

    db.add(new)
    db.commit()
    db.close()

    return jsonify({"message": "user registered"}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    db = SessionLocal()
    data = request.json

    username = data["username"]
    password = data["password"]

    user = db.query(User).filter(User.username == username).first()

    if not user or not bcrypt.checkpw(password.encode(), user.password_hash):
        return jsonify({"error": "invalid login"}), 401

    return jsonify({"message": "success", "user_id": user.id})
