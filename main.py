from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from datetime import datetime
import os

# Try to import psycopg2 (PostgreSQL). If not installed, use in-memory storage.
try:
    import psycopg2
    import psycopg2.extras
    DB_AVAILABLE = True
except ImportError:
    DB_AVAILABLE = False
    print("⚠️ psycopg2 not found — using in-memory storage (data resets on restart)")

app = FastAPI(title="She Can Foundation - Contact Form")

templates = Jinja2Templates(directory="templates")

# In-memory fallback storage
in_memory_messages = []
id_counter = 1

# ── Database Connection ──────────────────────────────────────────
def get_db():
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", 5432),
        database=os.getenv("DB_NAME", "shecan_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "yourpassword")
    )
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS contact_messages (
            id          SERIAL PRIMARY KEY,
            name        VARCHAR(100) NOT NULL,
            email       VARCHAR(150) NOT NULL,
            message     TEXT NOT NULL,
            submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()
    cur.close()
    conn.close()
    print("✅ PostgreSQL Database initialized!")

@app.on_event("startup")
async def startup_event():
    if DB_AVAILABLE:
        try:
            init_db()
        except Exception as e:
            print(f"⚠️ DB connection failed: {e} — falling back to in-memory storage")
    else:
        print("🟡 Running with in-memory storage. Install PostgreSQL for persistence.")

# ── Routes ───────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/submit", response_class=JSONResponse)
async def submit_form(
    name: str = Form(...),
    email: str = Form(...),
    message: str = Form(...)
):
    global id_counter

    # Validation
    if not name.strip() or len(name.strip()) < 2:
        raise HTTPException(status_code=400, detail="Please enter a valid name.")
    if "@" not in email or "." not in email:
        raise HTTPException(status_code=400, detail="Please enter a valid email address.")
    if not message.strip() or len(message.strip()) < 10:
        raise HTTPException(status_code=400, detail="Message must be at least 10 characters.")

    # Try PostgreSQL first
    if DB_AVAILABLE:
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO contact_messages (name, email, message) VALUES (%s, %s, %s) RETURNING id;",
                (name.strip(), email.strip().lower(), message.strip())
            )
            record_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return {"success": True, "message": "Form Submitted Successfully! 🎉", "id": record_id}
        except Exception:
            pass  # Fall through to in-memory

    # In-memory fallback
    record = {
        "id": id_counter,
        "name": name.strip(),
        "email": email.strip().lower(),
        "message": message.strip(),
        "submitted_at": datetime.now()
    }
    in_memory_messages.append(record)
    record_id = id_counter
    id_counter += 1
    return {"success": True, "message": "Form Submitted Successfully! 🎉", "id": record_id}

@app.get("/messages", response_class=HTMLResponse)
async def view_messages(request: Request):
    messages = []

    if DB_AVAILABLE:
        try:
            conn = get_db()
            cur = conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            cur.execute("SELECT * FROM contact_messages ORDER BY submitted_at DESC;")
            messages = cur.fetchall()
            cur.close()
            conn.close()
            return templates.TemplateResponse("admin.html", {"request": request, "messages": messages})
        except Exception:
            pass

    # Use in-memory
    messages = list(reversed(in_memory_messages))
    return templates.TemplateResponse("admin.html", {"request": request, "messages": messages})

@app.get("/health")
async def health():
    return {"status": "ok", "app": "She Can Foundation", "db": "postgresql" if DB_AVAILABLE else "in-memory"}