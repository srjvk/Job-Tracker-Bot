import sqlite3

DB_FILE = "jobs.db"

def get_connection():
    conn = sqlite3.connect(DB_FILE)

    conn.row_factory = sqlite3.Row
    return conn

def setup_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            stage TEXT DEFAULT 'Applied',
            date_added TEXT DEFAULT (date('now')),
            last_updated TEXT DEFAULT (date('now'))
        )
    """)
 
    conn.execute("""
        CREATE TABLE IF NOT EXISTS reminders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            app_id INTEGER NOT NULL,
            remind_date TEXT NOT NULL,
            sent INTEGER DEFAULT 0
        )
    """)
    
    conn.commit()
    conn.close()

def add_application(user_id, company, role):
    conn = get_connection()

    existing = conn.execute(
        "SELECT id FROM applications WHERE user_id = ? AND company = ? AND role = ?",(user_id, company, role)).fetchone()

    if existing:
        conn.close()
        return None
    conn.execute(
        "INSERT INTO applications (user_id, company, role) VALUES (?, ?, ?)",(user_id,company, role))
    conn.commit()

    app = conn.execute(
        "SELECT * FROM applications WHERE user_id = ? AND company = ? AND role = ?",(user_id, company, role)).fetchone()

    conn.close()
    return app

def update_stage(user_id, company, new_stage):
    conn = get_connection()
 
    app = conn.execute("SELECT * FROM applications WHERE user_id = ? AND company = ?",(user_id, company)).fetchone()
 
    if not app:
        conn.close()
        return None 
    conn.execute(
        "UPDATE applications SET stage = ?, last_updated = date('now') WHERE id = ?",(new_stage, app["id"]) )
    conn.commit()

    updated = conn.execute(
        "SELECT * FROM applications WHERE id = ?", (app["id"],)).fetchone()
 
    conn.close()
    return updated

def get_all_applications(user_id, stage_filter=None):
    conn = get_connection()
 
    if stage_filter:
        apps = conn.execute(
            "SELECT * FROM applications WHERE user_id = ? AND stage = ? ORDER BY date_added DESC",
            (user_id, stage_filter)
        ).fetchall()
    else:
        apps = conn.execute(
            "SELECT * FROM applications WHERE user_id = ? ORDER BY date_added DESC",
            (user_id,)
        ).fetchall()
 
    conn.close()
    return apps
 
 
def get_stats(user_id):
    conn = get_connection()
 
    # count how many apps are in each stage
    rows = conn.execute(
        "SELECT stage, COUNT(*) as count FROM applications WHERE user_id = ? GROUP BY stage",
        (user_id,)
    ).fetchall()
 
    conn.close()
    return rows
 
 
def add_reminder(user_id, app_id, remind_date):
    conn = get_connection()
    conn.execute(
        "INSERT INTO reminders (user_id, app_id, remind_date) VALUES (?, ?, ?)",
        (user_id, app_id, remind_date)
    )
    conn.commit()
    conn.close()
 
 
def get_due_reminders():
    
    # get all reminders where the date is today or earlier and haven't been sent yet
    conn = get_connection()
    rows = conn.execute("""
        SELECT reminders.*, applications.company, applications.role
        FROM reminders
        JOIN applications ON reminders.app_id = applications.id
        WHERE reminders.sent = 0 AND reminders.remind_date <= date('now')
    """).fetchall()
    conn.close()
    return rows
 
 
def mark_reminder_sent(reminder_id):
    conn = get_connection()
    conn.execute("UPDATE reminders SET sent = 1 WHERE id = ?", (reminder_id,))
    conn.commit()
    conn.close()
 
 
def get_stale_applications(user_id):
   
    conn = get_connection()
    apps = conn.execute("""
        SELECT * FROM applications
        WHERE user_id = ?
        AND stage NOT IN ('Offer', 'Rejected')
        AND julianday('now') - julianday(last_updated) > 7
        ORDER BY last_updated ASC
    """, (user_id,)).fetchall()
    conn.close()
    return apps


    