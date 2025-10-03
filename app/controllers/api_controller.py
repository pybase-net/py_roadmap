from flask import Blueprint, jsonify, request
from app.services.api_service import ApiService
from app.models.user import User

api_bp = Blueprint('api', __name__)
api_service = ApiService()


@api_bp.route('/users', methods=['GET'])
def get_users():
    """Get all users (API endpoint)."""
    try:
        users = api_service.get_all_users()
        return jsonify({
            'success': True,
            'data': users
        }), 200
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@api_bp.route('/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    """Get a specific user (API endpoint)."""
    try:
        user = api_service.get_user_by_id(user_id)
        if user:
            return jsonify({
                'success': True,
                'data': user
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'User not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@api_bp.route('/users', methods=['POST'])
def create_user():
    """Create a new user (API endpoint)."""
    try:
        data = request.get_json()
        result = api_service.create_user(data)
        
        if result['success']:
            return jsonify(result), 201
        else:
            return jsonify(result), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@api_bp.route('/health', methods=['GET'])
def health_check():
    """API health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'message': 'API is running properly'
    }), 200