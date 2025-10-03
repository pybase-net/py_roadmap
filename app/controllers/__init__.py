# Controllers package
from .main_controller import main_bp
from .auth_controller import auth_bp
from .api_controller import api_bp

__all__ = ['main_bp', 'auth_bp', 'api_bp']