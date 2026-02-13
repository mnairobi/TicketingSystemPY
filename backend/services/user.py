from models.user import User  # adjust if needed
from services.extensions import db
import bcrypt
from flask_jwt_extended import create_access_token


class UserService:

    @staticmethod
    def create_user(username, email, password, phone=None, role="ATTENDEE"):
        # --- Check email ---
        if User.query.filter_by(email=email).first():
            return {"error": "Email already exists"}, 400

        # --- Check username ---
        if User.query.filter_by(username=username).first():
            return {"error": "Username already exists"}, 400

        # --- Check phone (optional) ---
        if phone and User.query.filter_by(phone=phone).first():
            return {"error": "Phone already exists"}, 400
       
        allowed_roles = {"ATTENDEE", "STAFF", "ADMIN"}
        role = (role or "ATTENDEE").upper()
        if role not in allowed_roles:
            return {"error": "Invalid role"}, 400

        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

        new_user = User(
            username=username,
            email=email,
            phone=phone,
            password=hashed_password,
            role=role
        )

        db.session.add(new_user)
        db.session.commit()

        # access_token = create_access_token(identity=new_user.id)
        access_token = create_access_token(identity=str(new_user.id))

        return {
            "message": "Account created successfully",
            "access_token": access_token,
            "user": new_user.to_dict()
        }, 201

    @staticmethod
    def authenticate_user(email, password):
        user = User.query.filter_by(email=email).first()
        if not user or not bcrypt.checkpw(password.encode("utf-8"), user.password.encode("utf-8")):
            return {"message": "Invalid email or password"}, 401

        # access_token = create_access_token(identity=user.id)
        access_token = create_access_token(identity=str(user.id))

        return {
            "message": "Login successful",
            "access_token": access_token,
            "user": user.to_dict()
        }, 200

    @staticmethod
    def get_user_by_id(user_id):
        user = User.query.get(user_id)
        return user.to_dict() if user else None

    @staticmethod
    def get_all_users():
        return User.query.all()