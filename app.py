"""
Flask Todo App — Full CRUD
Routes: Home, Add, Edit, Delete, Mark Complete
"""

from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "todo_secret_key_2024"

# In-memory storage (list of dicts)
todos = []
counter = {"id": 1}

PRIORITIES = ["Low", "Medium", "High"]
CATEGORIES = ["Personal", "Work", "Study", "Shopping", "Health"]


def get_todo(todo_id):
    return next((t for t in todos if t["id"] == todo_id), None)


# ── READ: Home ────────────────────────────────────────────────────────
@app.route("/")
def index():
    filter_status   = request.args.get("status", "all")
    filter_priority = request.args.get("priority", "all")
    filter_category = request.args.get("category", "all")
    search_query    = request.args.get("q", "").strip().lower()

    filtered = todos[:]

    if filter_status == "pending":
        filtered = [t for t in filtered if not t["completed"]]
    elif filter_status == "completed":
        filtered = [t for t in filtered if t["completed"]]

    if filter_priority != "all":
        filtered = [t for t in filtered if t["priority"] == filter_priority]

    if filter_category != "all":
        filtered = [t for t in filtered if t["category"] == filter_category]

    if search_query:
        filtered = [t for t in filtered if search_query in t["title"].lower()
                    or search_query in t["description"].lower()]

    stats = {
        "total":     len(todos),
        "completed": sum(1 for t in todos if t["completed"]),
        "pending":   sum(1 for t in todos if not t["completed"]),
        "high":      sum(1 for t in todos if t["priority"] == "High" and not t["completed"]),
    }

    return render_template("index.html",
                           todos=filtered,
                           stats=stats,
                           priorities=PRIORITIES,
                           categories=CATEGORIES,
                           filter_status=filter_status,
                           filter_priority=filter_priority,
                           filter_category=filter_category,
                           search_query=search_query)


# ── CREATE: Add Todo ──────────────────────────────────────────────────
@app.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        title       = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority    = request.form.get("priority", "Medium")
        category    = request.form.get("category", "Personal")
        due_date    = request.form.get("due_date", "")

        if not title:
            flash("Title is required!", "danger")
            return render_template("add.html", priorities=PRIORITIES, categories=CATEGORIES)

        todo = {
            "id":          counter["id"],
            "title":       title,
            "description": description,
            "priority":    priority,
            "category":    category,
            "due_date":    due_date,
            "completed":   False,
            "created_at":  datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        todos.append(todo)
        counter["id"] += 1
        flash(f'Task "{title}" added successfully!', "success")
        return redirect(url_for("index"))

    return render_template("add.html", priorities=PRIORITIES, categories=CATEGORIES)


# ── UPDATE: Edit Todo ─────────────────────────────────────────────────
@app.route("/edit/<int:todo_id>", methods=["GET", "POST"])
def edit(todo_id):
    todo = get_todo(todo_id)
    if not todo:
        flash("Task not found!", "danger")
        return redirect(url_for("index"))

    if request.method == "POST":
        todo["title"]       = request.form.get("title", "").strip()
        todo["description"] = request.form.get("description", "").strip()
        todo["priority"]    = request.form.get("priority", "Medium")
        todo["category"]    = request.form.get("category", "Personal")
        todo["due_date"]    = request.form.get("due_date", "")

        if not todo["title"]:
            flash("Title is required!", "danger")
            return render_template("edit.html", todo=todo, priorities=PRIORITIES, categories=CATEGORIES)

        flash(f'Task "{todo["title"]}" updated!', "success")
        return redirect(url_for("index"))

    return render_template("edit.html", todo=todo, priorities=PRIORITIES, categories=CATEGORIES)


# ── TOGGLE: Complete/Incomplete ───────────────────────────────────────
@app.route("/toggle/<int:todo_id>")
def toggle(todo_id):
    todo = get_todo(todo_id)
    if todo:
        todo["completed"] = not todo["completed"]
        status = "completed" if todo["completed"] else "marked as pending"
        flash(f'Task "{todo["title"]}" {status}!', "info")
    return redirect(url_for("index"))


# ── DELETE: Remove Todo ───────────────────────────────────────────────
@app.route("/delete/<int:todo_id>")
def delete(todo_id):
    global todos
    todo = get_todo(todo_id)
    if todo:
        todos = [t for t in todos if t["id"] != todo_id]
        flash(f'Task "{todo["title"]}" deleted!', "warning")
    return redirect(url_for("index"))


# ── DELETE ALL COMPLETED ──────────────────────────────────────────────
@app.route("/clear_completed")
def clear_completed():
    global todos
    count = sum(1 for t in todos if t["completed"])
    todos = [t for t in todos if not t["completed"]]
    flash(f"{count} completed task(s) cleared!", "warning")
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Add sample todos on startup
    sample = [
        {"title": "Buy groceries", "description": "Milk, eggs, bread", "priority": "Medium", "category": "Shopping", "due_date": "2026-04-10"},
        {"title": "Complete Flask project", "description": "Finish task 4 of internship", "priority": "High", "category": "Study", "due_date": "2026-04-05"},
        {"title": "Morning run", "description": "5km run in the park", "priority": "Low", "category": "Health", "due_date": ""},
    ]
    for s in sample:
        todo = {
            "id":          counter["id"],
            "title":       s["title"],
            "description": s["description"],
            "priority":    s["priority"],
            "category":    s["category"],
            "due_date":    s["due_date"],
            "completed":   False,
            "created_at":  datetime.now().strftime("%d %b %Y, %I:%M %p"),
        }
        todos.append(todo)
        counter["id"] += 1

    app.run(debug=True)
