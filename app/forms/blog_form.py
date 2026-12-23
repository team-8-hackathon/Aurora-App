from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField
from wtforms.validators import DataRequired, Length, ValidationError
from flask_wtf.file import FileAllowed, FileField, FileRequired
from app.aws_helpers import ALLOWED_EXTENSIONS
from app.models import Topic


def topic_exists(form, field):
    if field.data and Topic.query.get(field.data) is None:
        raise ValidationError('That topic no longer exists.')


class BlogForm(FlaskForm):
    thumbnail=FileField('thumbnail', validators=[FileRequired(), FileAllowed(list(ALLOWED_EXTENSIONS))])
    title=StringField('title', validators=[DataRequired(), Length(max=500)])
    body=StringField('body', validators=[DataRequired(), Length(max=10000)])
    topic_id=IntegerField('topic_id', validators=[DataRequired(), topic_exists])
