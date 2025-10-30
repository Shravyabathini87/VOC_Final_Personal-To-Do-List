#!/usr/bin/env python3
"""
todo.py - Personal To-Do List Application (CLI)
Features:
 - Add, view, edit, complete, delete tasks
 - Categorize tasks (Work, Personal, Urgent, etc.)
 - Persistent storage using tasks.json
Usage: python todo.py
"""

import json
from dataclasses import dataclass, asdict
from typing import List
from pathlib import Path
import sys

DATA_FILE = Path(__file__).parent / "tasks.json"

@dataclass
class Task:
    title: str
    description: str = ""
    category: str = "General"
    completed: bool = False

    def mark_completed(self):
        self.completed = True

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(d):
        return Task(title=d.get("title",""),
                    description=d.get("description",""),
                    category=d.get("category","General"),
                    completed=d.get("completed",False))

def load_tasks() -> List[Task]:
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return [Task.from_dict(d) for d in data]
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_tasks(tasks: List[Task]):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump([t.to_dict() for t in tasks], f, indent=2, ensure_ascii=False)

def print_tasks(tasks: List[Task], show_all=True):
    if not tasks:
        print("No tasks found.")
        return
    for i, t in enumerate(tasks, start=1):
        if not show_all and t.completed:
            continue
        status = "✓" if t.completed else " "
        print(f"{i}. [{status}] {t.title}  ({t.category})")
        if t.description:
            print(f"    {t.description}")

def choose_task_index(tasks):
    print_tasks(tasks)
    if not tasks:
        return None
    try:
        idx = int(input("Enter task number: ").strip())
        if 1 <= idx <= len(tasks):
            return idx-1
    except ValueError:
        pass
    print("Invalid selection.")
    return None

def add_task(tasks):
    title = input("Title: ").strip()
    if not title:
        print("Title cannot be empty.")
        return
    description = input("Description (optional): ").strip()
    category = input("Category (e.g., Work, Personal, Urgent) [General]: ").strip() or "General"
    tasks.append(Task(title=title, description=description, category=category))
    print("Task added.")

def edit_task(tasks):
    idx = choose_task_index(tasks)
    if idx is None:
        return
    t = tasks[idx]
    print("Leave blank to keep current value.")
    title = input(f"Title [{t.title}]: ").strip() or t.title
    description = input(f"Description [{t.description}]: ").strip() or t.description
    category = input(f"Category [{t.category}]: ").strip() or t.category
    completed_input = input(f"Completed (y/n) [{ 'y' if t.completed else 'n' }]: ").strip().lower()
    t.title = title
    t.description = description
    t.category = category
    if completed_input in ("y","yes"):
        t.completed = True
    elif completed_input in ("n","no"):
        t.completed = False
    print("Task updated.")

def mark_completed(tasks):
    idx = choose_task_index(tasks)
    if idx is None:
        return
    tasks[idx].mark_completed()
    print("Task marked as completed.")

def delete_task(tasks):
    idx = choose_task_index(tasks)
    if idx is None:
        return
    confirm = input(f"Delete '{tasks[idx].title}'? (y/n): ").strip().lower()
    if confirm in ("y","yes"):
        tasks.pop(idx)
        print("Task deleted.")
    else:
        print("Delete cancelled.")

def filter_by_category(tasks):
    cat = input("Enter category to filter by: ").strip()
    filtered = [t for t in tasks if t.category.lower() == cat.lower()]
    if not filtered:
        print("No tasks in that category.")
        return
    print_tasks(filtered)

def main():
    tasks = load_tasks()
    menu = (
        "\nPersonal To-Do List\n"
        "1. Add Task\n"
        "2. View All Tasks\n"
        "3. View Active Tasks (not completed)\n"
        "4. Edit Task\n"
        "5. Mark Task Completed\n"
        "6. Delete Task\n"
        "7. Filter by Category\n"
        "8. Save & Exit\n"
        "9. Exit without Saving\n"
    )
    try:
        while True:
            print(menu)
            choice = input("Choose an option: ").strip()
            if choice == '1':
                add_task(tasks)
            elif choice == '2':
                print_tasks(tasks, show_all=True)
            elif choice == '3':
                print_tasks(tasks, show_all=False)
            elif choice == '4':
                edit_task(tasks)
            elif choice == '5':
                mark_completed(tasks)
            elif choice == '6':
                delete_task(tasks)
            elif choice == '7':
                filter_by_category(tasks)
            elif choice == '8':
                save_tasks(tasks)
                print("Tasks saved. Goodbye!")
                break
            elif choice == '9':
                print("Goodbye without saving.")
                break
            else:
                print("Invalid choice. Please enter a number from 1-9.")
    except KeyboardInterrupt:
        print("\nInterrupted. Saving tasks and exiting...")
        save_tasks(tasks)
        sys.exit(0)

if __name__ == "__main__":
    main()
