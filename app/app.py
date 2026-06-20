from flask import Flask, request, jsonify, render_template_string, redirect
import mysql.connector
import os
import time

app = Flask(__name__)

def get_db():
    retries = 10
    while retries > 0:
        try:
            conn = mysql.connector.connect(
                host=os.environ.get("DB_HOST", "mysql-service"),
                user=os.environ.get("DB_USER", "taskuser"),
                password=os.environ.get("DB_PASSWORD", "taskpass"),
                database=os.environ.get("DB_NAME", "taskdb")
            )
            return conn
        except Exception:
            retries -= 1
            time.sleep(3)
    raise Exception("Could not connect to database")

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Task Manager</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 700px; margin: 40px auto; padding: 20px; background: #f5f5f5; }
    h1 { color: #2c3e50; }
    .task { background: white; padding: 15px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); display: flex; justify-content: space-between; align-items: center; }
    form.add { background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    input[type=text] { width: 70%; padding: 8px; border: 1px solid #ddd; border-radius: 4px; }
    button { padding: 8px 16px; background: #3498db; color: white; border: none; border-radius: 4px; cursor: pointer; }
    button.del { background: #e74c3c; }
    button.done-btn { background: #2ecc71; }
    .done span.title { text-decoration: line-through; color: #aaa; }
    .badge { font-size: 12px; background: #2ecc71; color: white; padding: 2px 8px; border-radius: 10px; margin-left: 8px; }
    .actions { display: flex; gap: 6px; }
  </style>
</head>
<body>
  <h1>Task Manager <span class="badge">Running on Kubernetes</span></h1>
  <form class="add" method="POST" action="/add">
    <input type="text" name="title" placeholder="Enter a new task..." required>
    <button type="submit">Add Task</button>
  </form>
  {% for task in tasks %}
  <div class="task {{ 'done' if task[2] else '' }}">
    <span class="title">{{ task[1] }}</span>
    <div class="actions">
      <form method="POST" action="/toggle/{{ task[0] }}">
        <button type="submit" class="done-btn">{{ 'Undo' if task[2] else 'Done' }}</button>
      </form>
      <form method="POST" action="/delete/{{ task[0] }}">
        <button type="submit" class="del">Delete</button>
      </form>
    </div>
  </div>
  {% endfor %}
</body>
</html>
"""

@app.route("/")
def index():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT id, title, done FROM tasks ORDER BY id DESC")
    tasks = cur.fetchall()
    conn.close()
    return render_template_string(HTML, tasks=tasks)

@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if title:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO tasks (title, done) VALUES (%s, 0)", (title,))
        conn.commit()
        conn.close()
    return redirect("/")

@app.route("/toggle/<int:tid>", methods=["POST"])
def toggle(tid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE tasks SET done = NOT done WHERE id = %s", (tid,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:tid>", methods=["POST"])
def delete(tid):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM tasks WHERE id = %s", (tid,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/healthz")
def health():
    return jsonify({"status": "ok"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
