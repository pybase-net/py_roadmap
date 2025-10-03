from flask import Blueprint, render_template, request, jsonify
from app.services.main_service import MainService

main_bp = Blueprint('main', __name__)
main_service = MainService()


@main_bp.route('/')
def index():
    """Home page."""
    data = main_service.get_homepage_data()
    return render_template('main/index.html', data=data)


@main_bp.route('/about')
def about():
    """About page."""
    return render_template('main/about.html')


@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    """Contact page."""
    if request.method == 'POST':
        # Handle contact form submission
        form_data = {
            'name': request.form.get('name'),
            'email': request.form.get('email'),
            'message': request.form.get('message')
        }
        
        result = main_service.handle_contact_form(form_data)
        
        if result['success']:
            return render_template('main/contact.html', 
                                 success_message="Thank you for your message!")
        else:
            return render_template('main/contact.html', 
                                 error_message=result['message'])
    
    return render_template('main/contact.html')