from flask import Flask, render_template, request, jsonify
from dsa import CampusGraph, Stack, Queue, PriorityQueue, BinarySearchTree, DepartmentTree
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), "campus360.db")

# Sample campus map: edges represent walkable connections and distance is in metres.
campus = CampusGraph()
campus.add_edge("Main Gate", "Reception", 120)
campus.add_edge("Reception", "Block A", 90)
campus.add_edge("Reception", "Library", 150)
campus.add_edge("Block A", "Block B", 110)
campus.add_edge("Block A", "Cafeteria", 130)
campus.add_edge("Block B", "Auditorium", 100)
campus.add_edge("Block B", "Computer Lab", 70)
campus.add_edge("Library", "Cafeteria", 100)
campus.add_edge("Cafeteria", "Sports Complex", 180)
campus.add_edge("Auditorium", "Sports Complex", 210)
campus.add_edge("Library", "Admin Office", 80)
campus.add_edge("Admin Office", "Medical Centre", 95)
campus.add_edge("Medical Centre", "Main Gate", 260)

LOCATIONS = [
    {"name":"Main Gate", "type":"Entrance", "detail":"University's main entrance"},
    {"name":"Reception", "type":"Help & Information", "detail":"General student assistance"},
    {"name":"Block A", "type":"Academic Block", "detail":"Classrooms A-101 to A-304"},
    {"name":"Block B", "type":"Academic Block", "detail":"Classrooms B-101 to B-305"},
    {"name":"Library", "type":"Study Space", "detail":"Books, reading rooms and digital resources"},
    {"name":"Cafeteria", "type":"Food", "detail":"Student dining area"},
    {"name":"Auditorium", "type":"Events", "detail":"Seminars and university events"},
    {"name":"Computer Lab", "type":"Laboratory", "detail":"Computing and practical sessions"},
    {"name":"Sports Complex", "type":"Sports", "detail":"Indoor and outdoor sports facilities"},
    {"name":"Admin Office", "type":"Administration", "detail":"Administrative student services"},
    {"name":"Medical Centre", "type":"Healthcare", "detail":"First aid and medical assistance"},
]
ROOMS = [
    {"name":"A-101", "building":"Block A", "type":"Classroom"},
    {"name":"A-204", "building":"Block A", "type":"Classroom"},
    {"name":"A-305", "building":"Block A", "type":"Classroom"},
    {"name":"B-102", "building":"Block B", "type":"Classroom"},
    {"name":"B-205", "building":"Block B", "type":"Classroom"},
    {"name":"B-301", "building":"Block B", "type":"Classroom"},
    {"name":"C-Lab", "building":"Computer Lab", "type":"Laboratory"},
    {"name":"Seminar Hall", "building":"Auditorium", "type":"Hall"},
]

# HashMap-like dictionary for fast lookup, HashSet-like set for duplicate prevention.
directory = {
    "FAC-101": {"name":"Dr. A. Sharma", "role":"Faculty – Computer Science", "location":"Block A"},
    "FAC-102": {"name":"Prof. R. Mehta", "role":"Faculty – Mathematics", "location":"Block B"},
    "FAC-103": {"name":"Ms. P. Singh", "role":"Student Support", "location":"Reception"},
}
complaint_fingerprints = set()
activity_stack = Stack()
helpdesk_queue = Queue()
urgent_queue = PriorityQueue()

departments = DepartmentTree("University")
for dept in ["Engineering", "Management", "Design", "Sciences", "Law"]:
    departments.add(dept)

room_bst = BinarySearchTree()
for room in ROOMS:
    room_bst.insert(room["name"])

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL, category TEXT NOT NULL, message TEXT NOT NULL,
            priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS activity (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL, created_at TEXT NOT NULL
        )""")

init_db()

def log_activity(action):
    activity_stack.push(action)
    with db() as conn:
        conn.execute("INSERT INTO activity(action, created_at) VALUES (?, ?)",
                     (action, datetime.now().strftime("%d %b %Y, %I:%M %p")))

@app.route("/")
def home():
    return render_template("index.html", locations=LOCATIONS, rooms=ROOMS)

@app.get("/api/locations")
def get_locations():
    return jsonify(LOCATIONS)

@app.get("/api/search")
def search():
    q = request.args.get("q", "").strip().lower()
    results = [r for r in ROOMS if q in r["name"].lower() or q in r["building"].lower()]
    results += [l for l in LOCATIONS if q in l["name"].lower() or q in l["type"].lower()]
    return jsonify(results[:12])

@app.get("/api/route")
def route():
    start, end = request.args.get("start"), request.args.get("end")
    if not start or not end:
        return jsonify({"error":"Choose both a starting point and destination."}), 400
    result = campus.dijkstra(start, end)
    if result is None:
        return jsonify({"error":"No route found between these locations."}), 404
    path, distance = result
    log_activity(f"Route searched: {start} → {end}")
    return jsonify({"path":path, "distance":distance, "walking_minutes":max(1, round(distance / 75))})

@app.post("/api/complaints")
def create_complaint():
    data = request.get_json(force=True)
    name = data.get("name","").strip()
    category = data.get("category","General").strip()
    message = data.get("message","").strip()
    priority = data.get("priority","Normal")
    if not name or not message:
        return jsonify({"error":"Please enter your name and describe the issue."}), 400
    fingerprint = (name.lower(), category.lower(), message.lower())
    if fingerprint in complaint_fingerprints:
        return jsonify({"error":"This complaint appears to be a duplicate in this session."}), 409
    complaint_fingerprints.add(fingerprint)
    created = datetime.now().strftime("%d %b %Y, %I:%M %p")
    with db() as conn:
        cur = conn.execute("INSERT INTO complaints(name,category,message,priority,created_at) VALUES (?,?,?,?,?)",
                           (name,category,message,priority,created))
        cid = cur.lastrowid
    item = {"id":cid, "name":name, "category":category, "message":message,
            "priority":priority, "status":"Open", "created_at":created}
    if priority == "Urgent":
        urgent_queue.push(item, 1)
    else:
        helpdesk_queue.enqueue(item)
    log_activity(f"Help request #{cid} submitted ({priority})")
    return jsonify({"message":"Your request has been submitted.", "complaint":item})

@app.get("/api/complaints")
def list_complaints():
    with db() as conn:
        rows = conn.execute("SELECT * FROM complaints ORDER BY id DESC LIMIT 30").fetchall()
    return jsonify([dict(r) for r in rows])

@app.get("/api/complaints/next")
def next_complaint():
    # Urgent tickets are served first; regular tickets follow FIFO order.
    item = urgent_queue.pop()
    if item is None:
        item = helpdesk_queue.dequeue()
    if item is None:
        return jsonify({"message":"No pending requests in the in-memory service queue."})
    return jsonify({"message":"Next request in service order", "complaint":item})

@app.get("/api/directory")
def get_directory():
    return jsonify([{"id":k, **v} for k,v in directory.items()])

@app.get("/api/tree")
def get_tree():
    return jsonify({"departments":departments.to_dict(), "rooms_sorted":room_bst.inorder()})

@app.get("/api/activity")
def get_activity():
    with db() as conn:
        rows = conn.execute("SELECT action,created_at FROM activity ORDER BY id DESC LIMIT 8").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/activity/undo")
def undo_activity():
    last = activity_stack.pop()
    if last is None:
        return jsonify({"message":"No recent action available to undo in this session."})
    return jsonify({"message":f"Removed latest session history item: {last}"})

if __name__ == "__main__":
    app.run(debug=True)
