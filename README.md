# TaskFlow 📋

CLI tool for task management with priorities, categories, and productivity analytics.

## Features

- ✅ Add, complete, and delete tasks
- 📂 Organize tasks by categories
- ⚡ Set task priorities (HIGH, MEDIUM, LOW)
- ⏰ Track deadlines
- 📊 View productivity statistics
- 💾 Persistent storage with JSON
- 🎯 Filter tasks by status, priority, or category

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python taskflow.py add "Task name" --priority HIGH --category work --deadline "2026-09-15"
python taskflow.py list
python taskflow.py complete 1
python taskflow.py stats
python taskflow.py filter --category work --priority HIGH
```

## Commands

- `add` - Add a new task
- `list` - Show all tasks
- `complete` - Mark task as completed
- `delete` - Delete a task
- `stats` - Show productivity statistics
- `filter` - Filter tasks by criteria
