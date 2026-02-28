from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from flask_cors import CORS
import bcrypt
import os
from datetime import datetime
from config import Config

# Initialize extensions
db = SQLAlchemy()
jwt = JWTManager()

# =========================
# DATABASE MODELS (MOVED UP)
# =========================

class User(db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)


class File(db.Model):
    __tablename__ = "file"

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(200), nullable=False)
    owner_id = db.Column(db.Integer, nullable=False)
    upload_time = db.Column(db.DateTime, default=datetime.utcnow)


# =========================
# CREATE APP
# =========================

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    CORS(app)

    db.init_app(app)
    jwt.init_app(app)

    with app.app_context():
        db.create_all()

    return app


app = create_app()

# =========================
# ROUTES
# =========================

@app.route("/")
def home():
    return jsonify({"message": "Secure File API Running"})


@app.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"error": "Username and password required"}), 400

        if User.query.filter_by(username=username).first():
            return jsonify({"error": "User already exists"}), 400

        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        )

        new_user = User(
            username=username,
            password_hash=hashed_password.decode("utf-8")
        )

        db.session.add(new_user)
        db.session.commit()

        return jsonify({"message": "User registered successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()

        user = User.query.filter_by(
            username=data.get("username")
        ).first()

        if not user:
            return jsonify({"error": "Invalid credentials"}), 401

        if bcrypt.checkpw(
            data.get("password").encode("utf-8"),
            user.password_hash.encode("utf-8")
        ):
            access_token = create_access_token(identity=str(user.id))
            return jsonify({"access_token": access_token})

        return jsonify({"error": "Invalid credentials"}), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/upload", methods=["POST"])
@jwt_required()
def upload():
    try:
        user_id = int(get_jwt_identity())

        if "file" not in request.files:
            return jsonify({"error": "No file provided"}), 400

        file = request.files["file"]
        filename = file.filename

        upload_folder = app.config["UPLOAD_FOLDER"]

        if not os.path.exists(upload_folder):
            os.makedirs(upload_folder)

        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)

        new_file = File(
            filename=filename,
            owner_id=user_id
        )

        db.session.add(new_file)
        db.session.commit()

        return jsonify({"message": "File uploaded successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/files", methods=["GET"])
@jwt_required()
def list_files():
    try:
        user_id = int(get_jwt_identity())

        files = File.query.filter_by(owner_id=user_id).all()

        return jsonify([
            {
                "id": file.id,
                "filename": file.filename,
                "upload_time": file.upload_time
            }
            for file in files
        ])

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/download/<int:file_id>", methods=["GET"])
@jwt_required()
def download(file_id):
    try:
        user_id = int(get_jwt_identity())

        file = File.query.get(file_id)

        if not file:
            return jsonify({"error": "File not found"}), 404

        if file.owner_id != user_id:
            return jsonify({"error": "Unauthorized"}), 403

        return send_from_directory(
            app.config["UPLOAD_FOLDER"],
            file.filename,
            as_attachment=True
        )

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True)