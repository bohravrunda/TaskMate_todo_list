# tests/test_routes.py
import pytest
from app.main import create_app
from app.database import mongo

@pytest.fixture
def client():
    """Create Flask test client and clean DB before each test."""
    app = create_app()
    app.config['TESTING'] = True

    with app.test_client() as client:
        # Clean tasks & users for test user
        mongo.db.tasks.delete_many({"username": "testuser"})
        mongo.db.users.delete_many({"username": "testuser"})
        yield client

@pytest.fixture
def token(client):
    """Register and login a test user, return JWT token."""
    # Register user
    client.post('/register', json={"username": "testuser", "password": "1234"})
    # Login user
    res = client.post('/login', json={"username": "testuser", "password": "1234"})
    return res.get_json()['token']

def auth_header(token):
    """Return headers dict with Authorization."""
    return {'Authorization': f'Bearer {token}'}

# -------------------- TASK ROUTE TESTS --------------------

def test_add_task_route(client, token):
    res = client.post('/tasks',
        json={"title": "Test Task", "description": "Desc"},
        headers=auth_header(token)
    )
    assert res.status_code == 200
    data = res.get_json()
    assert data['title'] == "Test Task"
    assert data['description'] == "Desc"
    assert data['completed'] is False

def test_get_tasks_route(client, token):
    # Add a task first
    client.post('/tasks', json={"title": "Task 1"}, headers=auth_header(token))
    res = client.get('/tasks', headers=auth_header(token))
    assert res.status_code == 200
    data = res.get_json()
    assert len(data) >= 1
    assert any(task['title'] == "Task 1" for task in data)

def test_delete_task_route(client, token):
    res = client.post('/tasks', json={"title": "Task to delete"}, headers=auth_header(token))
    task_id = res.get_json()['_id']

    del_res = client.delete(f'/tasks/{task_id}', headers=auth_header(token))
    assert del_res.status_code == 200
    assert del_res.get_json()['message'] == "Task deleted"

def test_update_task_route(client, token):
    res = client.post('/tasks', json={"title": "Old Title"}, headers=auth_header(token))
    task_id = res.get_json()['_id']

    update_res = client.put(f'/tasks/{task_id}',
        json={"title": "New Title", "description": "Updated Desc"},
        headers=auth_header(token)
    )
    data = update_res.get_json()
    assert data['title'] == "New Title"
    assert data['description'] == "Updated Desc"

def test_toggle_complete_route(client, token):
    res = client.post('/tasks', json={"title": "Task Complete"}, headers=auth_header(token))
    task_id = res.get_json()['_id']

    patch_res = client.patch(f'/tasks/{task_id}/complete',
        json={"completed": True},
        headers=auth_header(token)
    )
    data = patch_res.get_json()
    assert data['completed'] is True

# -------------------- UNAUTHORIZED ACCESS --------------------
def test_tasks_without_token(client):
    res = client.get('/tasks')
    assert res.status_code == 401
