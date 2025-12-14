from flask import render_template, redirect, url_for, flash
from app import db
from app.auth import auth_blueprint
import sqlalchemy as sqla
from app.auth.auth_forms import RegistrationForm, LoginForm
from app.main.models import User
from flask_login import login_user, logout_user, current_user, login_required

# Registration Route
@auth_blueprint.route('/user/register', methods=['GET', 'POST'])
def register():
    rform = RegistrationForm()
    if rform.validate_on_submit():
        student = User(username=rform.username.data,
                          email=rform.email.data,
                          password = rform.password.data)
        student.set_password(rform.password.data)
        db.session.add(student)
        try:
            db.session.commit()
            flash('Congratulations, you are now a registered user!')
            return redirect(url_for('main.index'))
        except Exception as e:
            db.session.rollback()
            flash('An error occurred while registering. Please try again.', 'danger')
   
    return render_template('register.html', form=rform)
    

# Login Route
@auth_blueprint.route('/user/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        # If the user is already logged in, redirect them to the main page
        return redirect(url_for('main.index'))

    lform = LoginForm()

    if lform.validate_on_submit():
        # Query the user by username
        user = db.session.execute(sqla.select(User).where(User.username == lform.username.data)).scalar_one_or_none()

        if user is None:
            # If no user is found
            flash('No user found with that username.', 'danger')
            return redirect(url_for('auth.login'))

        # Check if the entered password matches the hashed password
        if not user.check_password(lform.password.data):
            flash('Invalid Password', 'danger')
            return redirect(url_for('auth.login'))

        # Login the user
        login_user(user, remember=lform.remember_me.data)
        flash(f'Welcome back, {user.username}!', 'success')
        return redirect(url_for('main.index'))

    # If form not valid or not submitted, return login page
    return render_template('login.html', form=lform)


# Logout Route
@auth_blueprint.route('/user/logout', methods=['GET'])
@login_required
def logout():
    logout_user()  # Log out the user using flask-login
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('main.index'))  # Redirect to the main page after logout
