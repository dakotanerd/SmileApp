from datetime import datetime
from flask import render_template, flash, redirect, url_for, request
import sqlalchemy as sqla
from app import db
from app.main.models import Post, Tag, postTags  
from app.main.forms import PostForm, SortForm  
from flask_login import login_required, current_user  
from flask import jsonify, request


from app.main import main_blueprint as bp_main

# Helper function to get the sort attribute
def get_sort_attribute(option):
    if option == 'date':
        return Post.timestamp.desc()  
    elif option == 'title':
        return Post.title
    elif option == 'likes':
        return Post.likes.desc()  
    elif option == 'happiness':
        return Post.happiness_level.desc()  
    else:
        return Post.timestamp.desc()  # Default sorting by date

@bp_main.route('/', methods=['GET', 'POST'])
@bp_main.route('/index', methods=['GET', 'POST'])
@login_required
def index():
    sort_form = SortForm()
    sort_attribute = Post.timestamp.desc()  # Default sorting by date (most recent first)

    # Default to showing all posts if form is not submitted
    posts = db.session.scalars(sqla.select(Post).filter(Post.deleted == False).order_by(sort_attribute))

    if sort_form.validate_on_submit():
        sort_attribute = get_sort_attribute(sort_form.sort_by.data)

        # Check if the "Display my posts only" checkbox is checked
        if sort_form.display_my_posts.data:
            posts = current_user.get_user_posts().filter(Post.deleted == False).order_by(sort_attribute)  # Only user posts and non-deleted
        else:
            posts = db.session.scalars(sqla.select(Post).filter(Post.deleted == False).order_by(sort_attribute))  # Non-deleted posts

    all_posts = posts.all()  
    post_count = len(all_posts)  

    return render_template('index.html', title="Smile Portal", posts=all_posts, post_count=post_count, sort_form=sort_form)



@bp_main.route('/like/<int:post_id>', methods=['POST'])
@login_required
def like(post_id):
    post = Post.query.get_or_404(post_id)
    post.likes += 1
    db.session.commit()

    # Return JSON response with the updated like count
    return jsonify({'post_id': post.id, 'like_count': post.likes})


@bp_main.route('/postsmile', methods=['GET', 'POST'])
@login_required  # Protect this route so that only logged-in users can create posts
def postsmile():
    form = PostForm()

    if form.validate_on_submit():
        title = form.title.data

        # Check if the title is available (not used by an active post and either unused or deleted previously)
        if not Post.check_unique_title(title):
            flash(f'The title "{title}" is already in use. Please choose a different title.', 'error')
            return redirect(url_for('main.postsmile'))

        # Create the new post since the title is unique or reused after deletion
        new_post = Post(
            title=title,
            body=form.body.data,
            timestamp=datetime.utcnow(),
            likes=0,
            happiness_level=form.happiness_level.data,
            user_id=current_user.id  # Set the user_id to the current user's id
        )

        # Add selected tags to the post
        for tag in form.tag.data:
            new_post.tags.append(tag)

        db.session.add(new_post)
        db.session.commit()
        flash(f'New smile post "{new_post.title}" created!', 'success')
        return redirect(url_for('main.index'))

    return render_template('create.html', title="Create a Smile Post", form=form)


@bp_main.route('/post/<int:post_id>/delete', methods=['POST'])
@login_required  # Protect this route so only logged-in users can delete posts
def delete_post(post_id):
    # Query the post with the specified post_id
    post = db.session.get(Post, post_id)
    
    if post:
        # Only allow deletion if the current user is the author of the post
        if post.user_id == current_user.id:
            # Set the deleted flag to True instead of deleting the post
            post.deleted = True
            db.session.commit()
            flash("Post successfully deleted.", 'success')
        else:
            flash("You are not authorized to delete this post.", 'error')
    else:
        flash("Post not found.", 'error')

    # Redirect to the main index page
    return redirect(url_for('main.index'))
