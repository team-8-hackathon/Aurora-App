from flask_wtf import FlaskForm
from wtforms import StringField
from wtforms.validators import DataRequired, Length

class SplashParagraphForm(FlaskForm):
    title = StringField('title', validators=[DataRequired(), Length(max=200)])
    paragraph = StringField('paragraph', validators=[DataRequired(), Length(max=1000)])
    header = StringField('header', validators=[DataRequired(), Length(max=250)])
