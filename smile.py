from config import Config
from app import create_app, db
from app.main.models import Post, Tag
import sqlalchemy as sqla
import sqlalchemy.orm as sqlo
from sqlalchemy import event

app = create_app(Config)

@app.shell_context_processor
def make_shell_context():
    return {'sqla': sqla, 'sqlo': sqlo, 'db': db, 'Post': Post, 'Tag': Tag}

# List of tags to insert
tags = ['funny', 'inspiring', 'true-story', 'heartwarming', 'friendship']

def insert_tags():
    # Insert tags into the Tag table
    for tag_name in tags:
        # Check if the tag already exists
        existing_tag = db.session.execute(sqla.select(Tag).where(Tag.name == tag_name)).fetchone()
        if not existing_tag:
            # Create a new Tag instance and insert
            new_tag = Tag(name=tag_name)
            db.session.add(new_tag)
    db.session.commit()

@app.before_request
def initDB():
    # Create all database tables
    db.create_all()
    
    # Insert tags after creating the tables
    insert_tags()

if __name__ == "__main__":
    app.run(debug=True)
