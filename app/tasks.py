from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from .models import Task, User
from . import db

tasks_bp = Blueprint('tasks', __name__)

VALID_STATUSES = ('pending', 'completed')
VALID_PRIORITIES = ('low', 'medium', 'high')


@tasks_bp.route('', methods=['GET'])
@login_required
def list_tasks():
    query = Task.query.filter(
        (Task.owner_id == current_user.id) | (Task.assigned_to == current_user.id)
    )

    status = request.args.get('status')
    if status:
        query = query.filter_by(status=status)

    search = request.args.get('search')
    if search:
        query = query.filter(Task.title.contains(search))

    assigned_to = request.args.get('assigned_to')
    if assigned_to:
        query = query.filter_by(assigned_to=assigned_to)

    tasks = query.order_by(Task.created_at.desc()).all()
    return jsonify({'tasks': [t.to_dict() for t in tasks]}), 200


@tasks_bp.route('', methods=['POST'])
@login_required
def create_task():
    data = request.get_json()
    if not data or 'title' not in data:
        return jsonify({'error': 'El título es requerido'}), 400

    if 'status' in data and data['status'] not in VALID_STATUSES:
        return jsonify({'error': f'Estado inválido. Use: {VALID_STATUSES}'}), 400

    if 'priority' in data and data['priority'] not in VALID_PRIORITIES:
        return jsonify({'error': f'Prioridad inválida. Use: {VALID_PRIORITIES}'}), 400

    assigned_to = data.get('assigned_to')
    if assigned_to and not db.session.get(User, assigned_to):
        return jsonify({'error': 'Usuario asignado no existe'}), 404

    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        status=data.get('status', 'pending'),
        priority=data.get('priority', 'medium'),
        owner_id=current_user.id,
        assigned_to=assigned_to,
    )
    db.session.add(task)
    db.session.commit()
    return jsonify({'message': 'Tarea creada exitosamente', 'task': task.to_dict()}), 201


@tasks_bp.route('/<int:task_id>', methods=['GET'])
@login_required
def get_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.owner_id != current_user.id and task.assigned_to != current_user.id:
        return jsonify({'error': 'No autorizado'}), 403
    return jsonify({'task': task.to_dict()}), 200


@tasks_bp.route('/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.owner_id != current_user.id:
        return jsonify({'error': 'Solo el propietario puede editar la tarea'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No hay datos para actualizar'}), 400

    if 'status' in data and data['status'] not in VALID_STATUSES:
        return jsonify({'error': f'Estado inválido. Use: {VALID_STATUSES}'}), 400

    if 'priority' in data and data['priority'] not in VALID_PRIORITIES:
        return jsonify({'error': f'Prioridad inválida. Use: {VALID_PRIORITIES}'}), 400

    if 'assigned_to' in data and data['assigned_to'] and not db.session.get(User, data['assigned_to']):
        return jsonify({'error': 'Usuario asignado no existe'}), 404

    for field in ('title', 'description', 'status', 'priority', 'assigned_to'):
        if field in data:
            setattr(task, field, data[field])

    task.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({'message': 'Tarea actualizada exitosamente', 'task': task.to_dict()}), 200


@tasks_bp.route('/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    if task.owner_id != current_user.id:
        return jsonify({'error': 'Solo el propietario puede eliminar la tarea'}), 403

    db.session.delete(task)
    db.session.commit()
    return jsonify({'message': 'Tarea eliminada exitosamente'}), 200
