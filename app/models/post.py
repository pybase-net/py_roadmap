from app import db
from app.models.base_model import BaseModel


class Post(BaseModel):
    """Post model for blog/content management."""
    
    __tablename__ = 'posts'
    
    title = db.Column(db.String(255), nullable=False)
    slug = db.Column(db.String(255), unique=True, nullable=False)
    content = db.Column(db.Text, nullable=False)
    excerpt = db.Column(db.Text, nullable=True)
    is_published = db.Column(db.Boolean, default=False, nullable=False)
    published_at = db.Column(db.DateTime, nullable=True)
    
    # Foreign key to User
    author_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Relationships
    author = db.relationship('User', backref=db.backref('posts', lazy=True))
    
    def __repr__(self):
        return f'<Post {self.title}>'
    
    @staticmethod
    def find_by_slug(slug):
        """Find post by slug."""
        return Post.query.filter_by(slug=slug).first()
    
    @staticmethod
    def get_published_posts():
        """Get all published posts."""
        return Post.query.filter_by(is_published=True).order_by(Post.published_at.desc()).all()
    
    def to_dict(self):
        """Convert to dictionary with author info."""
        data = super().to_dict()
        data['author'] = {
            'id': self.author.id,
            'username': self.author.username,
            'full_name': self.author.full_name
        } if self.author else None
        return data