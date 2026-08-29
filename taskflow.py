#!/usr/bin/env python3
"""
TaskFlow - CLI Task Management Tool
"""

import click
import json
import os
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from dataclasses import dataclass, asdict
from colorama import Fore, Style, init
from tabulate import tabulate

init(autoreset=True)

DATA_FILE = "tasks.json"


@dataclass
class Task:
    id: int
    title: str
    category: str
    priority: str
    deadline: Optional[str]
    completed: bool
    created_at: str


class TaskManager:
    def __init__(self, data_file: str = DATA_FILE):
        self.data_file = data_file
        self.tasks = self._load_tasks()

    def _load_tasks(self) -> List[Task]:
        """Load tasks from JSON file"""
        if not os.path.exists(self.data_file):
            return []
        
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Task(**task) for task in data]
        except json.JSONDecodeError:
            return []

    def _save_tasks(self):
        """Save tasks to JSON file"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump([asdict(task) for task in self.tasks], f, indent=2, ensure_ascii=False)

    def add_task(self, title: str, category: str = "General", priority: str = "MEDIUM", deadline: Optional[str] = None) -> Task:
        """Add a new task"""
        task_id = max([t.id for t in self.tasks], default=0) + 1
        task = Task(
            id=task_id,
            title=title,
            category=category,
            priority=priority,
            deadline=deadline,
            completed=False,
            created_at=datetime.now().isoformat()
        )
        self.tasks.append(task)
        self._save_tasks()
        return task

    def complete_task(self, task_id: int) -> bool:
        """Mark task as completed"""
        for task in self.tasks:
            if task.id == task_id:
                task.completed = True
                self._save_tasks()
                return True
        return False

    def delete_task(self, task_id: int) -> bool:
        """Delete a task"""
        self.tasks = [t for t in self.tasks if t.id != task_id]
        self._save_tasks()
        return len(self.tasks) < len([t for t in self.tasks if t.id != task_id])

    def get_tasks(self, status: Optional[str] = None, category: Optional[str] = None, priority: Optional[str] = None) -> List[Task]:
        """Get filtered tasks"""
        filtered = self.tasks
        
        if status == "completed":
            filtered = [t for t in filtered if t.completed]
        elif status == "pending":
            filtered = [t for t in filtered if not t.completed]
        
        if category:
            filtered = [t for t in filtered if t.category.lower() == category.lower()]
        
        if priority:
            filtered = [t for t in filtered if t.priority.upper() == priority.upper()]
        
        return filtered

    def get_stats(self) -> dict:
        """Get productivity statistics"""
        total = len(self.tasks)
        completed = sum(1 for t in self.tasks if t.completed)
        pending = total - completed
        
        by_category = {}
        by_priority = {}
        
        for task in self.tasks:
            by_category[task.category] = by_category.get(task.category, 0) + 1
            by_priority[task.priority] = by_priority.get(task.priority, 0) + 1
        
        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "completion_rate": f"{(completed/total*100):.1f}%" if total > 0 else "0%",
            "by_category": by_category,
            "by_priority": by_priority
        }


def format_task_row(task: Task) -> list:
    """Format task for table display"""
    status = Fore.GREEN + "✓" + Style.RESET_ALL if task.completed else Fore.RED + "✗" + Style.RESET_ALL
    
    priority_color = {
        "HIGH": Fore.RED,
        "MEDIUM": Fore.YELLOW,
        "LOW": Fore.GREEN
    }.get(task.priority, "")
    
    return [
        task.id,
        task.title[:30],
        task.category,
        priority_color + task.priority + Style.RESET_ALL,
        task.deadline or "-",
        status
    ]


@click.group()
def cli():
    """TaskFlow - Task Management CLI"""
    pass


@cli.command()
@click.argument('title')
@click.option('--category', default='General', help='Task category')
@click.option('--priority', default='MEDIUM', type=click.Choice(['HIGH', 'MEDIUM', 'LOW']), help='Task priority')
@click.option('--deadline', help='Task deadline (YYYY-MM-DD)')
def add(title, category, priority, deadline):
    """Add a new task"""
    manager = TaskManager()
    task = manager.add_task(title, category, priority, deadline)
    click.echo(Fore.GREEN + f"✓ Task added (ID: {task.id})" + Style.RESET_ALL)


@cli.command()
@click.option('--status', type=click.Choice(['completed', 'pending']), help='Filter by status')
@click.option('--category', help='Filter by category')
@click.option('--priority', type=click.Choice(['HIGH', 'MEDIUM', 'LOW']), help='Filter by priority')
def list(status, category, priority):
    """List all tasks"""
    manager = TaskManager()
    tasks = manager.get_tasks(status, category, priority)
    
    if not tasks:
        click.echo(Fore.YELLOW + "No tasks found" + Style.RESET_ALL)
        return
    
    headers = ["ID", "Title", "Category", "Priority", "Deadline", "Status"]
    rows = [format_task_row(task) for task in tasks]
    click.echo(tabulate(rows, headers=headers, tablefmt='grid'))


@cli.command()
@click.argument('task_id', type=int)
def complete(task_id):
    """Mark task as completed"""
    manager = TaskManager()
    if manager.complete_task(task_id):
        click.echo(Fore.GREEN + f"✓ Task {task_id} completed" + Style.RESET_ALL)
    else:
        click.echo(Fore.RED + f"✗ Task {task_id} not found" + Style.RESET_ALL)


@cli.command()
@click.argument('task_id', type=int)
def delete(task_id):
    """Delete a task"""
    manager = TaskManager()
    if manager.delete_task(task_id):
        click.echo(Fore.GREEN + f"✓ Task {task_id} deleted" + Style.RESET_ALL)
    else:
        click.echo(Fore.RED + f"✗ Task {task_id} not found" + Style.RESET_ALL)


@cli.command()
def stats():
    """Show productivity statistics"""
    manager = TaskManager()
    stats = manager.get_stats()
    
    click.echo(Fore.CYAN + "\n📊 Productivity Statistics" + Style.RESET_ALL)
    click.echo(f"Total tasks: {stats['total']}")
    click.echo(f"Completed: {Fore.GREEN}{stats['completed']}{Style.RESET_ALL}")
    click.echo(f"Pending: {Fore.YELLOW}{stats['pending']}{Style.RESET_ALL}")
    click.echo(f"Completion rate: {stats['completion_rate']}")
    
    if stats['by_category']:
        click.echo(f"\nBy category: {stats['by_category']}")
    if stats['by_priority']:
        click.echo(f"By priority: {stats['by_priority']}")


if __name__ == '__main__':
    cli()
