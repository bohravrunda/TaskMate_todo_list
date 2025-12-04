# app/task_manager.py

tasks = []

def add_task(task):
    tasks.append(task)

def delete_task(task):
    if task in tasks:
        tasks.remove(task)

def get_tasks():
    return tasks

def clear_tasks():
    tasks.clear()
