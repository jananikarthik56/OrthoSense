from flask import Flask, render_template, request, jsonify
import sqlite3, threading, time, json
from datetime import datetime
import serial
import serial.tools.list_ports

app = Flask(__name__)
DB = "orthosense.db"

sensor_state = {
    "connected": False,
    "port": None,
    "last": None,
    "session_id": None,
    "running": False
}
serial_thread = None
stop_event = threading.Event()

def db():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.executescript("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_code TEXT NOT NULL,
        name TEXT NOT NULL,
        age INTEGER,
        sex TEXT,
        location TEXT,
        contact TEXT,
        created_at TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS screenings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        created_at TEXT NOT NULL,
        status TEXT DEFAULT 'draft',
        FOREIGN KEY(patient_id) REFERENCES patients(id)
    );
    CREATE TABLE IF NOT EXISTS questionnaires (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        screening_id INTEGER NOT NULL,
        pain INTEGER,
        pain_severity INTEGER,
        walking INTEGER,
        stairs INTEGER,
        stiffness INTEGER,
        inactivity_stiffness INTEGER,
        standing INTEGER,
        mobility INTEGER,
        injury INTEGER,
        surgery INTEGER,
        duration TEXT,
        notes TEXT,
        FOREIGN KEY(screening_id) REFERENCES screenings(id)
    );
    CREATE TABLE IF NOT EXISTS movement_sessions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        screening_id INTEGER NOT NULL,
        started_at TEXT NOT NULL,
        ended_at TEXT,
        FOREIGN KEY(screening_id) REFERENCES screenings(id)
    );
    CREATE TABLE IF NOT EXISTS sensor_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        session_id INTEGER NOT NULL,
        timestamp_ms INTEGER,
        ax REAL, ay REAL, az REAL,
        gx REAL, gy REAL, gz REAL,
        temperature REAL,
        recorded_at TEXT NOT NULL,
        FOREIGN KEY(session_id) REFERENCES movement_sessions(id)
    );
    CREATE TABLE IF NOT EXISTS screening_results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        screening_id INTEGER NOT NULL,
        marker_level TEXT,
        summary TEXT,
        created_at TEXT NOT NULL,
        FOREIGN KEY(screening_id) REFERENCES screenings(id)
    );
    """)
    con.commit()
    con.close()

def questionnaire_score(data):
    # Transparent screening-support heuristic, NOT a diagnosis.
    score = 0
    if int(data.get("pain",0)): score += 2
    score += min(int(data.get("pain_severity",0)), 10)
    if int(data.get("walking",0)): score += 2
    if int(data.get("stairs",0)): score += 2
    if int(data.get("stiffness",0)): score += 2
    if int(data.get("inactivity_stiffness",0)): score += 1
    if int(data.get("standing",0)): score += 1
    if int(data.get("mobility",0)): score += 2
    if int(data.get("injury",0)): score += 1
    if int(data.get("surgery",0)): score += 1

    if score >= 14:
        level = "Higher screening indication"
    elif score >= 7:
        level = "Moderate screening indication"
    else:
        level = "Lower screening indication"

    summary = (
        "This is a screening-support result based on reported symptoms. "
        "It is not a diagnosis. Consider clinical evaluation when symptoms "
        "or functional limitations warrant further assessment."
    )
    return level, summary

def serial_worker(port, session_id):
    global sensor_state
    try:
        ser = serial.Serial(port, 115200, timeout=1)
        time.sleep(2)
        sensor_state["connected"] = True
        sensor_state["port"] = port
        sensor_state["running"] = True
        con = db()
        while not stop_event.is_set():
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line or line.startswith("OrthoSense") or line.startswith("ERROR"):
                continue
            p = line.split(",")
            if len(p) != 8:
                continue
            try:
                vals = [float(x) for x in p]
                timestamp_ms = int(vals[0])
                ax, ay, az, gx, gy, gz, temp = vals[1:]
            except ValueError:
                continue
            con.execute("""INSERT INTO sensor_data
                (session_id,timestamp_ms,ax,ay,az,gx,gy,gz,temperature,recorded_at)
                VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (session_id,timestamp_ms,ax,ay,az,gx,gy,gz,temp,datetime.now().isoformat()))
            con.commit()
            sensor_state["last"] = {
                "timestamp": timestamp_ms, "ax": ax, "ay": ay, "az": az,
                "gx": gx, "gy": gy, "gz": gz, "temperature": temp
            }
        con.close()
        ser.close()
    except Exception as e:
        sensor_state["connected"] = False
        sensor_state["running"] = False
        sensor_state["last"] = {"error": str(e)}
    finally:
        sensor_state["connected"] = False
        sensor_state["running"] = False

@app.route("/")
def index():
    return render_template("index.html")

@app.get("/api/ports")
def ports():
    return jsonify([{"device": p.device, "description": p.description}
                    for p in serial.tools.list_ports.comports()])

@app.post("/api/start-screening")
def start_screening():
    data = request.json
    required = ["patient_code", "name"]
    if not all(data.get(x) for x in required):
        return jsonify({"error":"Patient code and name are required."}), 400
    con = db()
    cur = con.execute("""INSERT INTO patients
        (patient_code,name,age,sex,location,contact,created_at)
        VALUES (?,?,?,?,?,?,?)""",
        (data["patient_code"],data["name"],data.get("age"),data.get("sex"),
         data.get("location"),data.get("contact"),datetime.now().isoformat()))
    patient_id = cur.lastrowid
    cur = con.execute("""INSERT INTO screenings(patient_id,created_at,status)
                         VALUES(?,?,?)""",
                      (patient_id,datetime.now().isoformat(),"in_progress"))
    screening_id = cur.lastrowid
    con.commit(); con.close()
    return jsonify({"screening_id": screening_id})

@app.post("/api/questionnaire")
def save_questionnaire():
    d = request.json
    con = db()
    con.execute("""INSERT INTO questionnaires
        (screening_id,pain,pain_severity,walking,stairs,stiffness,
         inactivity_stiffness,standing,mobility,injury,surgery,duration,notes)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (d["screening_id"],d.get("pain",0),d.get("pain_severity",0),
         d.get("walking",0),d.get("stairs",0),d.get("stiffness",0),
         d.get("inactivity_stiffness",0),d.get("standing",0),
         d.get("mobility",0),d.get("injury",0),d.get("surgery",0),
         d.get("duration",""),d.get("notes","")))
    con.commit(); con.close()
    return jsonify({"ok":True})

@app.post("/api/movement/start")
def movement_start():
    screening_id = request.json.get("screening_id")
    con = db()
    cur = con.execute("""INSERT INTO movement_sessions(screening_id,started_at)
                         VALUES(?,?)""",(screening_id,datetime.now().isoformat()))
    sid = cur.lastrowid
    con.commit(); con.close()
    sensor_state["session_id"] = sid
    return jsonify({"session_id":sid})

@app.post("/api/movement/connect")
def movement_connect():
    global serial_thread, stop_event
    port = request.json.get("port")
    session_id = request.json.get("session_id")
    if not port or not session_id:
        return jsonify({"error":"Port and session are required."}),400
    if sensor_state["running"]:
        return jsonify({"error":"Sensor is already running."}),400
    stop_event.clear()
    serial_thread = threading.Thread(target=serial_worker,args=(port,session_id),daemon=True)
    serial_thread.start()
    return jsonify({"ok":True})

@app.post("/api/movement/stop")
def movement_stop():
    stop_event.set()
    sid = sensor_state.get("session_id")
    if sid:
        con=db()
        con.execute("UPDATE movement_sessions SET ended_at=? WHERE id=?",
                    (datetime.now().isoformat(),sid))
        con.commit(); con.close()
    return jsonify({"ok":True})

@app.get("/api/sensor")
def sensor():
    return jsonify(sensor_state)

@app.post("/api/analyze")
def analyze():
    screening_id = request.json.get("screening_id")
    con=db()
    q=con.execute("SELECT * FROM questionnaires WHERE screening_id=? ORDER BY id DESC LIMIT 1",
                  (screening_id,)).fetchone()
    if not q:
        con.close()
        return jsonify({"error":"Complete the questionnaire first."}),400
    level, summary = questionnaire_score(q)
    con.execute("""INSERT INTO screening_results
                   (screening_id,marker_level,summary,created_at)
                   VALUES(?,?,?,?)""",
                (screening_id,level,summary,datetime.now().isoformat()))
    con.execute("UPDATE screenings SET status='completed' WHERE id=?",(screening_id,))
    con.commit(); con.close()
    return jsonify({"level":level,"summary":summary})

init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1",port=5000,debug=True)
