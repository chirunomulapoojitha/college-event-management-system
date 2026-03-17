from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "event_secret"


# ---------------- DATABASE ---------------- #

def init_db():

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS admins(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS events(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    date TEXT,
    location TEXT,
    status TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS registrations(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER,
    user_email TEXT
    )
    """)

    # create default admin
    cur.execute("SELECT * FROM admins WHERE username='admin'")
    admin = cur.fetchone()

    if not admin:
        cur.execute("INSERT INTO admins(username,password) VALUES('admin','admin123')")

    conn.commit()
    conn.close()


# ---------------- HOME ---------------- #

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- STUDENT REGISTER ---------------- #

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("events.db")
        cur = conn.cursor()

        cur.execute(
        "INSERT INTO users(name,email,password) VALUES(?,?,?)",
        (name,email,password)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# ---------------- STUDENT LOGIN ---------------- #

@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("events.db")
        cur = conn.cursor()

        cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email,password)
        )

        user = cur.fetchone()
        conn.close()

        if user:
            session["user_email"] = email
            return redirect("/dashboard")

    return render_template("login.html")


# ---------------- ADMIN LOGIN ---------------- #

@app.route("/admin_login", methods=["GET","POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("events.db")
        cur = conn.cursor()

        cur.execute(
        "SELECT * FROM admins WHERE username=? AND password=?",
        (username,password)
        )

        admin = cur.fetchone()
        conn.close()

        if admin:
            return redirect("/create_event")

    return render_template("admin_login.html")


# ---------------- DASHBOARD ---------------- #

@app.route("/dashboard")
def dashboard():

    search = request.args.get("search")

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    if search:
        cur.execute("""
        SELECT events.*,
        (SELECT COUNT(*) FROM registrations WHERE event_id=events.id)
        FROM events
        WHERE title LIKE ?
        """,('%'+search+'%',))
    else:
        cur.execute("""
        SELECT events.*,
        (SELECT COUNT(*) FROM registrations WHERE event_id=events.id)
        FROM events
        """)

    events = cur.fetchall()

    conn.close()

    return render_template("dashboard.html", events=events)


# ---------------- CREATE EVENT ---------------- #

@app.route("/create_event", methods=["GET","POST"])
def create_event():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        date = request.form["date"]
        location = request.form["location"]

        conn = sqlite3.connect("events.db")
        cur = conn.cursor()

        cur.execute(
        "INSERT INTO events(title,description,date,location,status) VALUES(?,?,?,?,?)",
        (title,description,date,location,"Open")
        )

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("create_event.html")


# ---------------- CLOSE EVENT ---------------- #

@app.route("/close_event/<int:id>")
def close_event(id):

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute(
    "UPDATE events SET status='Closed' WHERE id=?",
    (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")


# ---------------- DELETE EVENT ---------------- #

@app.route("/delete_event/<int:id>")
def delete_event(id):

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM events WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return redirect("/dashboard")


# ---------------- REGISTER EVENT ---------------- #

@app.route("/register_event/<int:event_id>")
def register_event(event_id):

    if "user_email" not in session:
        return redirect("/login")

    user_email = session["user_email"]

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("SELECT status FROM events WHERE id=?", (event_id,))
    event = cur.fetchone()

    if event[0] == "Closed":
        conn.close()
        return redirect("/dashboard")

    cur.execute(
    "SELECT * FROM registrations WHERE event_id=? AND user_email=?",
    (event_id,user_email)
    )

    already = cur.fetchone()

    if not already:

        cur.execute(
        "INSERT INTO registrations(event_id,user_email) VALUES(?,?)",
        (event_id,user_email)
        )

    conn.commit()
    conn.close()

    return redirect("/my_events")


# ---------------- MY EVENTS ---------------- #

@app.route("/my_events")
def my_events():

    user_email = session.get("user_email")

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT events.title,events.date,events.location
    FROM events
    JOIN registrations
    ON events.id = registrations.event_id
    WHERE registrations.user_email=?
    """,(user_email,))

    events = cur.fetchall()
    conn.close()

    return render_template("my_events.html", events=events)


# ---------------- PARTICIPANTS ---------------- #

@app.route("/participants/<int:event_id>")
def participants(event_id):

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("""
    SELECT registrations.id,users.name
    FROM users
    JOIN registrations
    ON users.email = registrations.user_email
    WHERE registrations.event_id=?
    """,(event_id,))

    users = cur.fetchall()

    conn.close()

    return render_template("participants.html", users=users, event_id=event_id)


# ---------------- DELETE PARTICIPANT ---------------- #

@app.route("/delete_participant/<int:id>/<int:event_id>")
def delete_participant(id,event_id):

    conn = sqlite3.connect("events.db")
    cur = conn.cursor()

    cur.execute("DELETE FROM registrations WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/participants/"+str(event_id))


# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    init_db()
    app.run(debug=True)