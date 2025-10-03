from werkzeug.security import check_password_hash, generate_password_hash
from app import db
from app.models.user import User


class AuthService:
    """Service class for authentication logic."""
    
    def authenticate_user(self, email, password):
        """Authenticate user with email and password."""
        if not email or not password:
            return {
                'success': False,
                'message': 'Email and password are required.'
            }
        
        user = User.find_by_email(email)
        
        if not user:
            return {
                'success': False,
                'message': 'Invalid email or password.'
            }
        
        if not user.check_password(password):
            return {
                'success': False,
                'message': 'Invalid email or password.'
            }
        
        if not user.is_active:
            return {
                'success': False,
                'message': 'Your account has been deactivated. Please contact support.'
            }
        
        return {
            'success': True,
            'message': 'Login successful!',
            'user_id': user.id,
            'user': user.to_dict()
        }
    
    def register_user(self, form_data):
        """Register a new user."""
        # Validation
        validation_result = self._validate_registration_data(form_data)
        if not validation_result['valid']:
            return {
                'success': False,
                'message': validation_result['message']
            }
        
        # Check if user already exists
        if User.find_by_email(form_data['email']):
            return {
                'success': False,
                'message': 'A user with this email already exists.'
            }
        
        if User.find_by_username(form_data['username']):
            return {
                'success': False,
                'message': 'A user with this username already exists.'
            }
        
        # Create new user
        try:
            user = User(
                username=form_data['username'],
                email=form_data['email']
            )
            user.set_password(form_data['password'])
            user.save()
            
            return {
                'success': True,
                'message': 'Registration successful! You can now log in.',
                'user_id': user.id
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': 'An error occurred during registration. Please try again.'
            }
    
    def get_user_by_id(self, user_id):
        """Get user by ID."""
        return User.query.get(user_id)
    
    def update_user_profile(self, user_id, profile_data):
        """Update user profile."""
        user = User.query.get(user_id)
        if not user:
            return {
                'success': False,
                'message': 'User not found.'
            }
        
        try:
            if 'first_name' in profile_data:
                user.first_name = profile_data['first_name']
            if 'last_name' in profile_data:
                user.last_name = profile_data['last_name']
            
            user.save()
            
            return {
                'success': True,
                'message': 'Profile updated successfully.',
                'user': user.to_dict()
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': 'An error occurred while updating your profile.'
            }
    
    def change_password(self, user_id, current_password, new_password):
        """Change user password."""
        user = User.query.get(user_id)
        if not user:
            return {
                'success': False,
                'message': 'User not found.'
            }
        
        if not user.check_password(current_password):
            return {
                'success': False,
                'message': 'Current password is incorrect.'
            }
        
        if len(new_password) < 8:
            return {
                'success': False,
                'message': 'New password must be at least 8 characters long.'
            }
        
        try:
            user.set_password(new_password)
            user.save()
            
            return {
                'success': True,
                'message': 'Password changed successfully.'
            }
        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'message': 'An error occurred while changing your password.'
            }
    
    def _validate_registration_data(self, form_data):
        """Validate registration form data."""
        username = form_data.get('username', '').strip()
        email = form_data.get('email', '').strip()
        password = form_data.get('password', '')
        confirm_password = form_data.get('confirm_password', '')
        
        if not username:
            return {'valid': False, 'message': 'Username is required.'}
        
        if len(username) < 3:
            return {'valid': False, 'message': 'Username must be at least 3 characters long.'}
        
        if not email:
            return {'valid': False, 'message': 'Email is required.'}
        
        if '@' not in email or '.' not in email:
            return {'valid': False, 'message': 'Please enter a valid email address.'}
        
        if not password:
            return {'valid': False, 'message': 'Password is required.'}
        
        if len(password) < 8:
            return {'valid': False, 'message': 'Password must be at least 8 characters long.'}
        
        if password != confirm_password:
            return {'valid': False, 'message': 'Passwords do not match.'}
        
        return {'valid': True}