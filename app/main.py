import os
from flask import Flask, render_template
from flask_jwt_extended import JWTManager  

from .database import init_db
from .routes import routes

def create_app(testing=False):
    template_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'templates')
    app = Flask(__name__, template_folder=template_dir)

    # JWT Config
    app.config["JWT_SECRET_KEY"] = "super-secret-key"  # Change this in production

    # Enable testing mode if requested
    if testing:
        app.config['TESTING'] = True
        # Optionally, use a separate test DB
        app.config['MONGO_URI'] = "mongodb://localhost:27017/testdb"

    jwt = JWTManager(app)  # Initialize JWTManager

    # Initialize DB
    init_db(app)

    # Register blueprint
    app.register_blueprint(routes)

    # Page 1 - login page
    @app.route('/')
    def user_info():
        return render_template('login.html')

    @app.route('/todo')
    def todo_page():
        return render_template('todo.html')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
