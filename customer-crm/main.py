from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, select
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import os

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./crm.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=True)
    phone = Column(String(50), nullable=True)
    status = Column(String(30), nullable=False, default="lead")  # lead|active|lost
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

def init_db():
    Base.metadata.create_all(bind=engine)

app = FastAPI(title="Customer CRM")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
def _startup():
    init_db()

@app.get("/", response_class=HTMLResponse)
def index(request: Request, q: str = "", status: str = ""):
    with SessionLocal() as db:
        stmt = select(Customer).order_by(Customer.created_at.desc())
        if status:
            stmt = stmt.where(Customer.status == status)
        if q:
            like = f"%{q}%"
            stmt = stmt.where(Customer.name.ilike(like) | Customer.email.ilike(like) | Customer.phone.ilike(like))
        customers = db.execute(stmt).scalars().all()

        stats = {
            "total": len(customers) if not status and not q else db.execute(select(Customer)).scalars().all(),
        }
    # compute stats separately for correctness
    with SessionLocal() as db:
        all_customers = db.execute(select(Customer)).scalars().all()
        total = len(all_customers)
        lead = sum(1 for c in all_customers if c.status == "lead")
        active = sum(1 for c in all_customers if c.status == "active")
        lost = sum(1 for c in all_customers if c.status == "lost")

    return templates.TemplateResponse("customers_list.html", {
        "request": request,
        "customers": customers,
        "q": q,
        "status": status,
        "stats": {"total": total, "lead": lead, "active": active, "lost": lost}
    })

@app.get("/customers/new", response_class=HTMLResponse)
def new_customer(request: Request):
    return templates.TemplateResponse("customer_form.html", {"request": request, "customer": None})

@app.post("/customers/new")
def create_customer(
    name: str = Form(...),
    email: str = Form(""),
    phone: str = Form(""),
    status: str = Form("lead"),
    notes: str = Form("")
):
    name = name.strip()
    if not name:
        raise HTTPException(400, "Name is required")

    with SessionLocal() as db:
        c = Customer(
            name=name,
            email=email.strip() or None,
            phone=phone.strip() or None,
            status=status.strip() or "lead",
            notes=notes.strip() or None,
        )
        db.add(c)
        db.commit()

    return RedirectResponse(url="/", status_code=303)

@app.get("/customers/{customer_id}", response_class=HTMLResponse)
def customer_detail(request: Request, customer_id: int):
    with SessionLocal() as db:
        c = db.get(Customer, customer_id)
        if not c:
            raise HTTPException(404, "Customer not found")
        return templates.TemplateResponse("customer_detail.html", {"request": request, "customer": c})

@app.get("/customers/{customer_id}/edit", response_class=HTMLResponse)
def edit_customer(request: Request, customer_id: int):
    with SessionLocal() as db:
        c = db.get(Customer, customer_id)
        if not c:
            raise HTTPException(404, "Customer not found")
        return templates.TemplateResponse("customer_form.html", {"request": request, "customer": c})

@app.post("/customers/{customer_id}/edit")
def update_customer(
    customer_id: int,
    name: str = Form(...),
    email: str = Form(""),
    phone: str = Form(""),
    status: str = Form("lead"),
    notes: str = Form("")
):
    with SessionLocal() as db:
        c = db.get(Customer, customer_id)
        if not c:
            raise HTTPException(404, "Customer not found")

        c.name = name.strip() or c.name
        c.email = email.strip() or None
        c.phone = phone.strip() or None
        c.status = status.strip() or c.status
        c.notes = notes.strip() or None
        db.commit()

    return RedirectResponse(url=f"/customers/{customer_id}", status_code=303)

@app.post("/customers/{customer_id}/delete")
def delete_customer(customer_id: int):
    with SessionLocal() as db:
        c = db.get(Customer, customer_id)
        if not c:
            raise HTTPException(404, "Customer not found")
        db.delete(c)
        db.commit()
    return RedirectResponse(url="/", status_code=303)

@app.post("/seed")
def seed():
    init_db()
    samples = [
        {"name": "Müller GmbH", "email": "kontakt@mueller.de", "phone": "+49 351 123456", "status": "lead", "notes": "Interesse an Website + E-Mail Setup"},
        {"name": "Bäckerei Schneider", "email": "info@baeckerei-schneider.de", "phone": "+49 351 987654", "status": "active", "notes": "Wartungsvertrag läuft"},
        {"name": "Autohaus König", "email": "service@autohaus-koenig.de", "phone": "+49 351 222333", "status": "lost", "notes": "Budget zu klein"},
    ]
    with SessionLocal() as db:
        for s in samples:
            db.add(Customer(**s))
        db.commit()
    return RedirectResponse(url="/", status_code=303)
