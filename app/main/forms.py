from flask_wtf import FlaskForm
from wtforms import BooleanField, StringField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length
from wtforms_sqlalchemy.fields import QuerySelectMultipleField
from wtforms.widgets import ListWidget, CheckboxInput
from app.main.models import Tag  # Import your Tag model
from werkzeug.security import generate_password_hash


# PostForm for creating a new post
class PostForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])  # Title of the post
    happiness_level = SelectField(
        'Happiness Level',
        choices=[
            (3, "I can't stop smiling"),
            (2, "Really happy"),
            (1, "Happy")
        ]
    )
    
    # Field for selecting multiple tags
    tag = QuerySelectMultipleField(
        'Tag',
        query_factory=lambda: Tag.query.all(),  # Function to retrieve all tags from the database
        get_label=lambda tag: tag.name,  # Function to get the tag's name for display
        widget=ListWidget(prefix_label=False),  # Use ListWidget to display tags
        option_widget=CheckboxInput()  # Each tag will be displayed as a checkbox
    )
    
    # Body for the smile message
    body = TextAreaField('Body', validators=[
        DataRequired(),  # Ensures the field is not empty
        Length(min=1, max=1500)  # Validates length: at least 1 character and at most 1500 characters
    ])
    
    submit = SubmitField('Post')  # Submit button for the form


# SortForm for selecting the sort attribute
class SortForm(FlaskForm):
    sort_by = SelectField(
        'Sort by',
        choices=[
            ('date', 'Date'),
            ('title', 'Title'),
            ('likes', '# of likes'),
            ('happiness', 'Happiness level')
        ]
    )

    display_my_posts = BooleanField('Display my posts only', default=False)
    
    submit = SubmitField('Refresh')  # Submit button to refresh the sorting
