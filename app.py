from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import sqlite3
from pathlib import Path


DB_PATH = Path("people.db")

app = FastAPI()
from fastapi.staticfiles import StaticFiles
app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                first_name TEXT NOT NULL,
                last_name TEXT NOT NULL,
                birth_date TEXT NOT NULL
            )
        """)
        conn.commit()


@app.on_event("startup")
def startup():
    init_db()


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/add")
def add_person(
    first_name: str = Form(...),
    last_name: str = Form(...),
    birth_date: str = Form(...),
):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO people (first_name, last_name, birth_date) VALUES (?, ?, ?)",
            (first_name.strip(), last_name.strip(), birth_date.strip())
        )
        conn.commit()
    return RedirectResponse(url="/", status_code=303)


@app.get("/search", response_class=HTMLResponse)
def search_page(request: Request):
    return templates.TemplateResponse("search.html", {"request": request, "results": None})


@app.post("/search", response_class=HTMLResponse)
def search_person(request: Request, query: str = Form(...)):
    q = query.strip()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            """
            SELECT id, first_name, last_name, birth_date
            FROM people
            WHERE first_name LIKE ? OR last_name LIKE ? OR birth_date LIKE ?
            ORDER BY id DESC
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%")
        )
        results = cur.fetchall()

    return templates.TemplateResponse(
        "search.html",
        {"request": request, "results": results, "query": q}
    )


@app.post("/delete")
def delete_person(person_id: int = Form(...)):
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("DELETE FROM people WHERE id = ?", (person_id,))
        conn.commit()
    return RedirectResponse(url="/search", status_code=303)