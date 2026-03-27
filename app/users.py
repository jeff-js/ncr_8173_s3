from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from .models import User
from . import db

users_bp = Blueprint('users', __name__)


@users_bp.route('', methods=['GET'])
@login_required
def list_users():
    users = User.query.all()
    return jsonify({'users': [u.to_dict() for u in users]}), 200


@users_bp.route('/profile', methods=['GET'])
@login_required
def get_profile():
    return jsonify({'user': current_user.to_dict()}), 200


@users_bp.route('/profile', methods=['PUT'])
@login_required
def update_profile():
    data = request.get_json()
    if not data:
        return jsonify({'error': 'No hay datos para actualizar'}), 400

    if 'username' in data:
        existing = User.query.filter_by(username=data['username']).first()
        if existing and existing.id != current_user.id:
            return jsonify({'error': 'El nombre de usuario ya existe'}), 409
        current_user.username = data['username']

    if 'email' in data:
        existing = User.query.filter_by(email=data['email']).first()
        if existing and existing.id != current_user.id:
            return jsonify({'error': 'El email ya está registrado'}), 409
        current_user.email = data['email']

    db.session.commit()
    return jsonify({'message': 'Perfil actualizado exitosamente', 'user': current_user.to_dict()}), 200


@users_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    data = request.get_json()
    if not data or not all(k in data for k in ('current_password', 'new_password')):
        return jsonify({'error': 'current_password y new_password son requeridos'}), 400

    if not current_user.check_password(data['current_password']):
        return jsonify({'error': 'Contraseña actual incorrecta'}), 401

    if len(data['new_password']) < 6:
        return jsonify({'error': 'La nueva contraseña debe tener al menos 6 caracteres'}), 400

    current_user.set_password(data['new_password'])
    db.session.commit()
    return jsonify({'message': 'Contraseña actualizada exitosamente'}), 200
