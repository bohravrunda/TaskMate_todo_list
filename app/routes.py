


# from flask import Blueprint, request, jsonify
# from bson.objectid import ObjectId
# from .database import mongo

# routes = Blueprint('routes', __name__)

# # Helper: get username from query param (or later from auth)
# def get_username():
#     return request.args.get('username')  # e.g., /tasks?username=vrunda

# # GET all tasks for a user
# @routes.route('/tasks', methods=['GET'])
# def get_tasks():
#     username = get_username()
#     if not username:
#         return jsonify({"error": "Username required"}), 400

#     tasks = list(mongo.db.tasks.find({"username": username}))
#     for t in tasks:
#         t['_id'] = str(t['_id'])
#     return jsonify(tasks)

# # POST add new task
# @routes.route('/tasks', methods=['POST'])
# def add_task():
#     username = get_username()
#     if not username:
#         return jsonify({"error": "Username required"}), 400

#     data = request.get_json()
#     title = data.get('title')
#     description = data.get('description', '')
#     if not title:
#         return jsonify({"error": "Title is required"}), 400

#     task_id = mongo.db.tasks.insert_one({
#         "username": username,
#         "title": title,
#         "description": description,
#         "completed": False
#     }).inserted_id

#     return jsonify({"_id": str(task_id), "title": title, "description": description, "completed": False})

# # DELETE task
# @routes.route('/tasks/<id>', methods=['DELETE'])
# def delete_task(id):
#     username = get_username()
#     if not username:
#         return jsonify({"error": "Username required"}), 400

#     result = mongo.db.tasks.delete_one({"_id": ObjectId(id), "username": username})
#     if result.deleted_count == 0:
#         return jsonify({"error": "Task not found"}), 404
#     return jsonify({"message": "Task deleted"})

# # PUT update task
# @routes.route('/tasks/<id>', methods=['PUT'])
# def update_task(id):
#     username = get_username()
#     if not username:
#         return jsonify({"error": "Username required"}), 400

#     data = request.get_json()
#     title = data.get('title')
#     description = data.get('description', '')
#     if not title:
#         return jsonify({"error": "Title is required"}), 400

#     result = mongo.db.tasks.update_one(
#         {"_id": ObjectId(id), "username": username},
#         {"$set": {"title": title, "description": description}}
#     )
#     if result.matched_count == 0:
#         return jsonify({"error": "Task not found"}), 404

#     return jsonify({"_id": id, "title": title, "description": description})

# # PATCH toggle completion
# @routes.route('/tasks/<id>/complete', methods=['PATCH'])
# def toggle_complete(id):
#     username = get_username()
#     if not username:
#         return jsonify({"error": "Username required"}), 400

#     data = request.get_json()
#     completed = data.get('completed', False)
#     result = mongo.db.tasks.update_one(
#         {"_id": ObjectId(id), "username": username},
#         {"$set": {"completed": completed}}
#     )
#     if result.matched_count == 0:
#         return jsonify({"error": "Task not found"}), 404

#     return jsonify({"_id": id, "completed": completed})


from flask import Blueprint, request, jsonify
from bson.objectid import ObjectId
from flask_bcrypt import Bcrypt
from flask_jwt_extended import (
    JWTManager, create_access_token, jwt_required, get_jwt_identity
)
from .database import mongo

routes = Blueprint('routes', __name__)
bcrypt = Bcrypt()
jwt = JWTManager()

# ------------------- AUTH ROUTES -------------------

@routes.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({'error': 'Username and password required'}), 400

    if mongo.db.users.find_one({'username': username}):
        return jsonify({'error': 'User already exists'}), 400

    hashed = bcrypt.generate_password_hash(password).decode('utf-8')
    mongo.db.users.insert_one({'username': username, 'password': hashed})
    return jsonify({'message': 'User registered successfully'}), 201


@routes.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    user = mongo.db.users.find_one({'username': username})
    if not user or not bcrypt.check_password_hash(user['password'], password):
        return jsonify({'error': 'Invalid credentials'}), 401

    token = create_access_token(identity=username)
    # Return username as well for frontend
    return jsonify({
        'token': token,
        'username': username,
        'purpose': "My Tasks",    # optional, if you want
        'details': "Some details" # optional
    }), 200



# ------------------- TASK ROUTES -------------------

@routes.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks():
    username = get_jwt_identity()
    tasks = list(mongo.db.tasks.find({"username": username}))
    for t in tasks:
        t['_id'] = str(t['_id'])
    return jsonify(tasks)


@routes.route('/tasks', methods=['POST'])
@jwt_required()
def add_task():
    username = get_jwt_identity()
    data = request.get_json()
    title = data.get('title')
    description = data.get('description', '')

    if not title:
        return jsonify({"error": "Title is required"}), 400

    task_id = mongo.db.tasks.insert_one({
        "username": username,
        "title": title,
        "description": description,
        "completed": False
    }).inserted_id

    return jsonify({
        "_id": str(task_id),
        "title": title,
        "description": description,
        "completed": False
    })


@routes.route('/tasks/<id>', methods=['DELETE'])
@jwt_required()
def delete_task(id):
    username = get_jwt_identity()
    result = mongo.db.tasks.delete_one({"_id": ObjectId(id), "username": username})
    if result.deleted_count == 0:
        return jsonify({"error": "Task not found"}), 404
    return jsonify({"message": "Task deleted"})


@routes.route('/tasks/<id>', methods=['PUT'])
@jwt_required()
def update_task(id):
    username = get_jwt_identity()
    data = request.get_json()
    title = data.get('title')
    description = data.get('description', '')

    if not title:
        return jsonify({"error": "Title is required"}), 400

    result = mongo.db.tasks.update_one(
        {"_id": ObjectId(id), "username": username},
        {"$set": {"title": title, "description": description}}
    )
    if result.matched_count == 0:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({"_id": id, "title": title, "description": description})


@routes.route('/tasks/<id>/complete', methods=['PATCH'])
@jwt_required()
def toggle_complete(id):
    username = get_jwt_identity()
    data = request.get_json()
    completed = data.get('completed', False)

    result = mongo.db.tasks.update_one(
        {"_id": ObjectId(id), "username": username},
        {"$set": {"completed": completed}}
    )
    if result.matched_count == 0:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({"_id": id, "completed": completed})
