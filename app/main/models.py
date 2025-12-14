from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app import db, login_manager
import sqlalchemy as sqla
import sqlalchemy.orm as sqlo
from typing import Optional

# Association table for many-to-many relationship between Post and Tag
postTags = db.Table('post_tags',
    db.Column('post_id', db.Integer, db.ForeignKey('posts.id'), primary_key=True),
    db.Column('tag_id', db.Integer, db.ForeignKey('tags.id'), primary_key=True)
)

class Post(db.Model):
    __tablename__ = 'posts'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    body = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    likes = db.Column(db.Integer, default=0)  # Field to track likes count
    happiness_level = db.Column(db.Integer)

    # New column to mark the post as deleted or not
    deleted = db.Column(db.Boolean, default=False)

    # Foreign key for user who wrote the post
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)  # Reference to User model
    
    # Relationship to User model (many-to-one relationship)
    user = db.relationship('User', back_populates='posts')

    # Relationship to Tag model (no cascade delete)
    tags = db.relationship('Tag', 
                           secondary=postTags, 
                           primaryjoin=(postTags.c.post_id == id), 
                           back_populates='posts', 
                           lazy='dynamic')

    def get_tags(self):
        return self.tags.all()  # Fetches all associated tags

    @staticmethod
    def check_unique_title(title):
        """
        Ensures the title is unique among non-deleted posts.
        """
        existing_post = db.session.query(Post).filter(
            Post.title == title, Post.deleted == False).first()

        if existing_post:
            return False  # Title is in use and not deleted, cannot be reused

        existing_deleted_post = db.session.query(Post).filter(
            Post.title == title, Post.deleted == True).first()

        if existing_deleted_post:
            return True  # The title was deleted and is now available for reuse

        return True

    def increment_likes(self):
        """Method to increment the likes count for this post."""
        self.likes += 1
        db.session.commit()


class Tag(db.Model):
    __tablename__ = 'tags'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), index=True, unique=True)

    # Relationship to Post model
    posts = db.relationship('Post', 
                            secondary=postTags, 
                            primaryjoin=(postTags.c.tag_id == id), 
                            back_populates='tags', 
                            lazy='dynamic')

    def __repr__(self):
        return f'<Tag id={self.id}, name={self.name}>'

class User(db.Model, UserMixin):
    __tablename__ = 'users'

    # Define the fields and constraints
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    
    # Relationship to Post model (one-to-many relationship)
    posts = db.relationship('Post', back_populates='user', lazy='dynamic')

    def __init__(self, username, email, password):
        self.username = username
        self.email = email
        self.set_password(password)

    def __repr__(self):
        return f'<User {self.id}, {self.username}>'

    def set_password(self, password):
        """Hashes the password using PBKDF2 by default."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verifies if the entered password matches the stored hash."""
        return check_password_hash(self.password_hash, password)

    @login_manager.user_loader
    def load_user(id):
        return db.session.get(User, int(id))

    def get_user_posts(self):
        """Fetches all posts by this user."""
        return self.posts

    def __str__(self):
        return f'{self.username} ({self.email})'
