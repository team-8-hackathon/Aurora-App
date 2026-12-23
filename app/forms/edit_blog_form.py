from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField
from wtforms.validators import DataRequired, Length
from flask_wtf.file import FileField, FileAllowed
from app.aws_helpers import ALLOWED_EXTENSIONS
from .blog_form import topic_exists

class EditBlogForm(FlaskForm):
    thumbnail=FileField('thumbnail', validators=[FileAllowed(list(ALLOWED_EXTENSIONS))])
    title=StringField('title', validators=[DataRequired(), Length(max=500)])
    body=StringField('body', validators=[DataRequired(), Length(max=10000)])
    topic_id=IntegerField('topic', validators=[DataRequired(), topic_exists])
