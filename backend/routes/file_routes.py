import os
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
from database import SessionLocal
from models import User, FileRecord
from crypto_utils import generate_aes_key, encrypt_bytes, decrypt_bytes


file_bp = Blueprint("file", __name__, url_prefix="/file")

UPLOAD_DIR = "backend/uploads"
DOWNLOAD_DIR = "backend/downloads"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)


@file_bp.route("/upload", methods=["POST"])
def upload_file():
    db = SessionLocal()

    uid = request.form.get("user_id")
    file = request.files.get("file")

    if not uid or not file:
        return jsonify({"error": "fields missing"}), 400

    if not db.query(User).filter(User.id == int(uid)).first():
        return jsonify({"error": "user not found"}), 404

    filename = secure_filename(file.filename)
    file_bytes = file.read()

    aes_key = generate_aes_key()
    enc, nonce = encrypt_bytes(file_bytes, aes_key)

    enc_path = os.path.join(UPLOAD_DIR, filename + ".enc")
    with open(enc_path, "wb") as f:
        f.write(enc)

    record = FileRecord(
        user_id=uid,
        filename=filename,
        enc_file_path=enc_path,
        aes_key=aes_key,
        aes_nonce=nonce,
    )

    db.add(record)
    db.commit()
    db.close()

    return jsonify({"message": "uploaded", "file_id": record.id})


@file_bp.route("/download/<int:file_id>", methods=["POST"])
def download_file(file_id):
    db = SessionLocal()

    uid = request.json.get("user_id")

    rec = db.query(FileRecord).filter(FileRecord.id == file_id).first()

    if not rec or rec.user_id != int(uid):
        return jsonify({"error": "not allowed"}), 403

    with open(rec.enc_file_path, "rb") as f:
        enc = f.read()

    dec = decrypt_bytes(enc, rec.aes_nonce, rec.aes_key)

    path = os.path.join(DOWNLOAD_DIR, rec.filename)
    with open(path, "wb") as f:
        f.write(dec)

    db.close()

    return jsonify({"message": "decrypted", "file_path": path})
