import os
from flask import Flask, request, redirect
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect, generate_csrf
from .release import release_commands
from .models import db, Admin
from .api.testimonial_routes import testimonial_routes
from .config import Config
from .health import HEALTH_PATHS, health_routes
from .api.subs_routes import subs_routes
from .api.topic_routes import topic_routes
from .api.blog_routes import blog_routes
from .api.auth_routes import auth_routes
from .api.media_routes import media_routes
from .api.splash_routes import splash_routes

# The React build is copied to app/static when the image is built
app = Flask(__name__, static_folder='static', static_url_path='')

# Setup login manager
login = LoginManager(app)

@login.unauthorized_handler
def login_required_error():
    return {'errors': ['Unauthorized']}, 401

@login.user_loader
def load_user(id):
    return Admin.query.get(int(id))

app.cli.add_command(release_commands)

app.config.from_object(Config)

app.register_blueprint(health_routes)
app.register_blueprint(media_routes, url_prefix='/media')
app.register_blueprint(testimonial_routes, url_prefix='/api/testimonial')
app.register_blueprint(topic_routes, url_prefix='/api/topics')
app.register_blueprint(blog_routes, url_prefix='/api/blogs')
app.register_blueprint(auth_routes, url_prefix='/api/auth')
app.register_blueprint(subs_routes, url_prefix='/api/subs')
app.register_blueprint(splash_routes, url_prefix='/api/splash')


db.init_app(app)
Migrate(app, db)

# Application Security
CORS(app)


@app.before_request
def https_redirect():
    if (
        app.config['FORCE_HTTPS']
        and request.path not in HEALTH_PATHS
        and request.headers.get('X-Forwarded-Proto') == 'http'
    ):
        return redirect(request.url.replace('http://', 'https://', 1), code=301)


@app.after_request
def inject_csrf_token(response):
    # Images are cached and shared, so they must not carry anyone's cookie
    if request.path not in HEALTH_PATHS and not request.path.startswith('/media/'):
        response.set_cookie(
            'csrf_token',
            generate_csrf(),
            secure=app.config['FORCE_HTTPS'],
            samesite='Strict',
            httponly=True)
    return response


@app.route("/api/docs")
def api_help():
    """
    Returns all API routes and their doc strings
    """
    acceptable_methods = ['GET', 'POST', 'PUT', 'PATCH', 'DELETE']
    route_list = { rule.rule: [[ method for method in rule.methods if method in acceptable_methods ],
                    app.view_functions[rule.endpoint].__doc__ ]
                    for rule in app.url_map.iter_rules() if rule.endpoint != 'static' }
    return route_list


@app.route('/')
def react_root():
    return react_page()


@app.errorhandler(404)
def not_found(e):
    """Unknown pages belong to the React app, which has its own router."""
    if request.path.startswith(('/api/', '/media/', '/static/')):
        return {'errors': 'Not found'}, 404
    return react_page()


@app.errorhandler(413)
def too_large(e):
    return {'errors': ['Images must be smaller than 10 MB.']}, 413


def react_page():
    if not os.path.exists(os.path.join(app.static_folder, 'index.html')):
        return {'errors': 'The frontend has not been built'}, 404
    return app.send_static_file('index.html')
