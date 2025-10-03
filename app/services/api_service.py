from app.models.user import User
from app.models.post import Post


class ApiService:
    """Service class for API-related operations."""
    
    def get_all_users(self):
        """Get all users for API response."""
        users = User.query.filter_by(is_active=True).all()
        return [user.to_dict() for user in users]
    
    def get_user_by_id(self, user_id):
        """Get a specific user by ID for API response."""
        user = User.query.get(user_id)
        if user and user.is_active:
            return user.to_dict()
        return None
    
    def create_user(self, data):
        """Create a new user via API."""
        # Validation
        if not data.get('username') or not data.get('email') or not data.get('password'):
            return {
                'success': False,
                'message': 'Username, email, and password are required.'
            }
        
        # Check for existing users
        if User.find_by_email(data['email']):
            return {
                'success': False,
                'message': 'A user with this email already exists.'
            }
        
        if User.find_by_username(data['username']):
            return {
                'success': False,
                'message': 'A user with this username already exists.'
            }
        
        try:
            user = User(
                username=data['username'],
                email=data['email'],
                first_name=data.get('first_name'),
                last_name=data.get('last_name')
            )
            user.set_password(data['password'])
            user.save()
            
            return {
                'success': True,
                'message': 'User created successfully.',
                'data': user.to_dict()
            }
        except Exception as e:
            return {
                'success': False,
                'message': 'An error occurred while creating the user.'
            }
    
    def get_all_posts(self):
        """Get all published posts for API response."""
        posts = Post.get_published_posts()
        return [post.to_dict() for post in posts]
    
    def get_post_by_id(self, post_id):
        """Get a specific post by ID for API response."""
        post = Post.query.get(post_id)
        if post and post.is_published:
            return post.to_dict()
        return None
    
    def create_post(self, data, author_id):
        """Create a new post via API."""
        if not data.get('title') or not data.get('content'):
            return {
                'success': False,
                'message': 'Title and content are required.'
            }
        
        try:
            post = Post(
                title=data['title'],
                slug=self._generate_slug(data['title']),
                content=data['content'],
                excerpt=data.get('excerpt'),
                author_id=author_id,
                is_published=data.get('is_published', False)
            )
            
            if post.is_published:
                from datetime import datetime
                post.published_at = datetime.utcnow()
            
            post.save()
            
            return {
                'success': True,
                'message': 'Post created successfully.',
                'data': post.to_dict()
            }
        except Exception as e:
            return {
                'success': False,
                'message': 'An error occurred while creating the post.'
            }
    
    def get_user_stats(self):
        """Get user statistics for API response."""
        total_users = User.query.filter_by(is_active=True).count()
        total_posts = Post.query.filter_by(is_published=True).count()
        
        return {
            'total_users': total_users,
            'total_posts': total_posts,
            'active_users': total_users,  # Simplified for demo
            'pending_posts': Post.query.filter_by(is_published=False).count()
        }
    
    def _generate_slug(self, title):
        """Generate a URL-friendly slug from title."""
        import re
        slug = title.lower()
        slug = re.sub(r'[^a-z0-9]+', '-', slug)
        slug = slug.strip('-')
        
        # Ensure uniqueness
        base_slug = slug
        counter = 1
        while Post.find_by_slug(slug):
            slug = f"{base_slug}-{counter}"
            counter += 1
        
        return slug