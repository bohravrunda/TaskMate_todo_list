from flask_pymongo import PyMongo

mongo = PyMongo()

def init_db(app):
    # Configure the MongoDB URI
    app.config["MONGO_URI"] = "mongodb://localhost:27017/todo_db"
    
    # Initialize PyMongo with the app
    mongo.init_app(app)
    
    # Return the database object for easier access in routes
    return mongo.db
