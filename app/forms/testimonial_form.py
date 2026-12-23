from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, BooleanField
from wtforms.validators import DataRequired, Length, NumberRange
from flask_wtf.file import FileField, FileAllowed
from app.aws_helpers import ALLOWED_EXTENSIONS

class TestimonialForm(FlaskForm):
  profile_pic = FileField('profile_pic', validators=[FileAllowed(list(ALLOWED_EXTENSIONS))])
  first_name = StringField('first_name', validators=[DataRequired(), Length(max=200)])
  last_name = StringField('last_name', validators=[DataRequired(), Length(max=200)])
  stars = IntegerField('stars', validators=[DataRequired(), NumberRange(min=1, max=5)])
  body = StringField('body', validators=[DataRequired(), Length(max=1000)])
  favorited = BooleanField('favorited')
