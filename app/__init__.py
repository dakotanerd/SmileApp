from flask import Flask
from config import Config
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_moment import Moment


# Initialize extensions
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
moment = Moment()

def create_app(config_class=Config):
    # Initialize the Flask app
    app = Flask(__name__)
    app.config.from_object(config_class)  # Load configuration from Config class
    app.static_folder = config_class.STATIC_FOLDER
    app.template_folder = config_class.TEMPLATE_FOLDER_MAIN

    # Initialize the extensions with the app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    moment.init_app(app)

    # Configure the login manager
    login_manager.login_view = 'auth.login'  # Redirects to the 'auth.login' route if the user is not logged in

    # Register blueprints
    from app.main import main_blueprint as main
    main.template_folder = config_class.TEMPLATE_FOLDER_MAIN  # Specify template folder for the main blueprint
    app.register_blueprint(main)

    from app.auth import auth_blueprint as auth
    auth.template_folder = config_class.TEMPLATE_FOLDER_AUTH  # Specify template folder for the auth blueprint
    app.register_blueprint(auth)

    from app.errors import error_blueprint as errors
    errors.template_folder = config_class.TEMPLATE_FOLDER_ERRORS  # Specify template folder for the errors blueprint
    app.register_blueprint(errors)

    return app
