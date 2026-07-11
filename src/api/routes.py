from flask import request, jsonify, Blueprint
from api.models import db, User
from api.utils import APIException
from flask_cors import CORS

from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)

api = Blueprint("api", __name__)

CORS(api)


    #  singup

@api.route("/signup", methods=["POST"])
def signup():

    body = request.get_json()

    email = body.get("email")
    password = body.get("password")

    if not email or not password:
        return jsonify({
            "msg": "Debes completar todos los campos"
        }), 400

    user = User.query.filter_by(email=email).first()

    if user:
        return jsonify({
            "msg": "Ese correo ya está registrado"
        }), 400

    new_user = User(
        email=email,
        is_active=True
    )

    new_user.set_password(password)

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "msg": "Usuario creado correctamente"
    }), 201

    # Login

@api.route("/login", methods=["POST"])
def login():

    body = request.get_json()

    email = body.get("email")
    password = body.get("password")

    user = User.query.filter_by(email=email).first()

    if user is None:
        return jsonify({
            "msg": "Correo o contraseña incorrectos"
        }), 401

    if not user.check_password(password):
        return jsonify({
            "msg": "Correo o contraseña incorrectos"
        }), 401

    token = create_access_token(identity=str(user.id))

    return jsonify({
        "token": token,
        "user": user.serialize()
    }), 200


    # private

@api.route("/private", methods=["GET"])
@jwt_required()
def private():

    user_id = get_jwt_identity()

    user = User.query.get(user_id)

    return jsonify({
        "msg": f"Bienvenido {user.email}",
        "user": user.serialize()
    }), 200