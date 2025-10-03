from datetime import datetime


class MainService:
    """Service class for main application logic."""
    
    def get_homepage_data(self):
        """Get data for the homepage."""
        return {
            'message': 'Welcome to Flask MVC!',
            'timestamp': datetime.now().isoformat(),
            'features': [
                'MVC Architecture',
                'Flask Blueprints',
                'SQLAlchemy ORM',
                'TailwindCSS',
                'Alpine.js'
            ],
            'stats': {
                'total_users': 150,
                'total_posts': 75,
                'active_sessions': 12
            }
        }
    
    def handle_contact_form(self, form_data):
        """Process contact form submission."""
        # Basic validation
        if not all([form_data.get('name'), form_data.get('email'), form_data.get('message')]):
            return {
                'success': False,
                'message': 'All fields are required.'
            }
        
        if len(form_data.get('message', '')) < 10:
            return {
                'success': False,
                'message': 'Message must be at least 10 characters long.'
            }
        
        # In a real application, you would:
        # 1. Save to database
        # 2. Send email notification
        # 3. Add to queue for processing
        
        # For demo purposes, we'll just log it
        self._log_contact_form(form_data)
        
        return {
            'success': True,
            'message': 'Thank you for your message! We will get back to you soon.'
        }
    
    def _log_contact_form(self, form_data):
        """Log contact form submission (demo purpose)."""
        print(f"Contact form submitted by {form_data['name']} ({form_data['email']})")
        print(f"Message: {form_data['message']}")
    
    def get_navigation_items(self):
        """Get navigation menu items."""
        return [
            {'name': 'Home', 'url': 'main.index'},
            {'name': 'About', 'url': 'main.about'},
            {'name': 'Contact', 'url': 'main.contact'},
        ]