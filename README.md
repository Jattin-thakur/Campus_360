# Campus360 – Integrated Student Assistance & Dijkstra Navigation

Campus360 is a Flask-based academic prototype that combines the original student-assistance dashboard with an interactive schematic campus map and shortest-route highlighting.

## Features
- Overview dashboard and popular destinations
- Interactive schematic campus map: click one marker to choose the start, then another to choose the destination
- Shortest walking route calculated with Dijkstra's algorithm and highlighted on the map
- Room and facility search
- Student complaints/helpdesk with urgent priority handling
- Faculty directory
- Campus department hierarchy and sorted room index
- Recent activity history and session undo
- SQLite persistence for complaints and activity records

## Tech stack
- Python and Flask
- HTML, CSS, JavaScript, SVG
- SQLite
- Data structures and algorithms: weighted graph, Dijkstra, stack, queue, priority queue, hash-based lookup/set, binary search tree, and general tree

## Run on Windows PowerShell
Open this `Campus360` folder in VS Code, then run:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000 in your browser.

## Navigation use
1. Open **Campus navigation** from the sidebar.
2. Choose the start and destination from the dropdowns, or click two map markers (first start, second destination).
3. Click **Find shortest route**.
4. The shortest route is highlighted in purple, with the ordered stops and estimated distance shown in the route panel.

## Important demo-data note
The campus graph, map positions, room records, faculty directory, and distances are sample data for demonstration. They are not verified measurements or an official map of Lovely Professional University. Replace them with validated campus locations, connections, and distances before relying on them for real navigation. This prototype does not use GPS or live positioning.

## Main files
- `app.py` – Flask routes, sample campus data, database and feature integration
- `dsa.py` – graph, Dijkstra, stack, queue, priority queue and tree implementations
- `templates/index.html` – dashboard and navigation interface
- `static/app.js` – frontend interactions and interactive map rendering
- `static/style.css` – dashboard and map styling
- `requirements.txt` – Python dependencies
