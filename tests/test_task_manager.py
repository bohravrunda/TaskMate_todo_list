from app.task_manager import add_task, delete_task, get_tasks, clear_tasks

def test_add_task():
    clear_tasks()
    add_task("Test task")
    assert "Test task" in get_tasks()
