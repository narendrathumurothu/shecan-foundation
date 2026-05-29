# 🌸 She Can Foundation — Full Stack Project
**Stack:** FastAPI + PostgreSQL + HTML/CSS/JS

---

## 📁 Project Structure
```
shecan-fullstack/
├── main.py              ← FastAPI backend
├── requirements.txt     ← Python dependencies
├── templates/
│   ├── index.html       ← Contact Form page
│   └── admin.html       ← Admin view (all submissions)
└── README.md
```

---

## ⚙️ Setup Instructions

### Step 1 — Install Python packages
```bash
pip install -r requirements.txt
```

### Step 2 — Setup PostgreSQL Database
```sql
-- Open psql and run:
CREATE DATABASE shecan_db;
```

### Step 3 — Configure DB credentials in main.py
Edit these lines in `main.py`:
```python
host=os.getenv("DB_HOST", "localhost"),
database=os.getenv("DB_NAME", "shecan_db"),
user=os.getenv("DB_USER", "postgres"),
password=os.getenv("DB_PASSWORD", "yourpassword")  # ← change this
```

### Step 4 — Run the server
```bash
uvicorn main:app --reload
```

### Step 5 — Open in browser
```
http://localhost:8000         ← Contact Form
http://localhost:8000/messages ← Admin Panel (all submissions)
http://localhost:8000/docs    ← FastAPI auto docs (Swagger UI)
```

---

## ✅ Features
- Contact form with Name, Email, Message fields
- Server-side + Client-side validation
- PostgreSQL database storage with timestamps
- Reference ID on successful submission
- Admin panel to view all submissions
- She Can Foundation branded UI
- Fully responsive design
- FastAPI auto-generated API docs at `/docs`

---

## 🌐 API Endpoints
| Method | Endpoint   | Description              |
|--------|-----------|--------------------------|
| GET    | /         | Contact Form page        |
| POST   | /submit   | Submit form (saves to DB)|
| GET    | /messages | Admin - view all entries |
| GET    | /health   | Health check             |
| GET    | /docs     | Swagger API docs         |

---

Built with ❤️ for She Can Foundation Internship Task
