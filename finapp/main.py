from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
import numpy_financial as npf
import json
import os

# ── Database ──────────────────────────────────────────────────────────────────
DATABASE_URL = "sqlite:///./app.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Calculation(Base):
    __tablename__ = "calculations"
    id        = Column(Integer, primary_key=True, index=True)
    category  = Column(String)
    formula   = Column(String)
    inputs    = Column(Text)
    result    = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

Base.metadata.create_all(bind=engine)

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="FinCalc Pro")
templates = Jinja2Templates(directory="templates")

if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

# ── Calculation Logic ──────────────────────────────────────────────────────────
def do_calc(formula: str, params: dict) -> tuple[str, str]:
    """Returns (result_string, category)"""
    f = formula

    if f == "simple_interest":
        P, r, t = float(params["principal"]), float(params["rate"])/100, float(params["time"])
        return f"${P*r*t:,.4f}", "Time Value of Money"

    elif f == "compound_interest":
        P, r, n, t = float(params["principal"]), float(params["rate"])/100, float(params["n"]), float(params["time"])
        result = P * (1 + r/n)**(n*t)
        return f"${result:,.4f}", "Time Value of Money"

    elif f == "present_value":
        FV, r, n = float(params["future_value"]), float(params["rate"])/100, float(params["periods"])
        result = FV / (1 + r)**n
        return f"${result:,.4f}", "Time Value of Money"

    elif f == "future_value":
        PV, r, n = float(params["present_value"]), float(params["rate"])/100, float(params["periods"])
        result = PV * (1 + r)**n
        return f"${result:,.4f}", "Time Value of Money"

    elif f == "fv_annuity":
        PMT, r, n = float(params["payment"]), float(params["rate"])/100, float(params["periods"])
        result = PMT * (((1+r)**n - 1) / r)
        return f"${result:,.4f}", "Annuities"

    elif f == "pv_annuity":
        PMT, r, n = float(params["payment"]), float(params["rate"])/100, float(params["periods"])
        result = PMT * ((1 - (1+r)**-n) / r)
        return f"${result:,.4f}", "Annuities"

    elif f == "straight_line_dep":
        cost, salvage, life = float(params["cost"]), float(params["salvage"]), float(params["life"])
        result = (cost - salvage) / life
        return f"${result:,.4f} / year", "Depreciation"

    elif f == "declining_balance":
        cost, rate, year = float(params["cost"]), float(params["rate"])/100, int(params["year"])
        bv = cost * (1 - rate)**year
        return f"${bv:,.4f}", "Depreciation"

    elif f == "break_even":
        FC, P, VC = float(params["fixed_costs"]), float(params["price"]), float(params["variable_cost"])
        result = FC / (P - VC)
        return f"{result:,.4f} units", "Break-Even Analysis"

    elif f == "npv":
        rate = float(params["rate"])/100
        cfs  = [float(x.strip()) for x in params["cash_flows"].split(",")]
        result = npf.npv(rate, cfs)
        return f"${result:,.4f}", "Investment & Cash Flows"

    elif f == "irr":
        cfs = [float(x.strip()) for x in params["cash_flows"].split(",")]
        result = npf.irr(cfs) * 100
        return f"{result:.4f}%", "Investment & Cash Flows"

    elif f == "payback_period":
        initial = float(params["initial_investment"])
        cfs = [float(x.strip()) for x in params["cash_flows"].split(",")]
        cumulative, period = 0, 0
        for i, cf in enumerate(cfs):
            cumulative += cf
            if cumulative >= initial:
                period = i + 1
                break
        if period == 0:
            return "Never recovers", "Investment & Cash Flows"
        return f"{period} periods", "Investment & Cash Flows"

    elif f == "bcr":
        benefits = float(params["benefits"])
        costs    = float(params["costs"])
        result   = benefits / costs
        return f"{result:.4f}", "Investment & Cash Flows"

    return "Unknown formula", "General"


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    db = SessionLocal()
    history = db.query(Calculation).order_by(Calculation.timestamp.desc()).all()
    db.close()
    return templates.TemplateResponse("index.html", {"request": request, "history": history})


@app.post("/calculate", response_class=HTMLResponse)
async def calculate(request: Request):
    form = await request.form()
    data = dict(form)
    formula = data.pop("formula", "")

    try:
        result, category = do_calc(formula, data)
        db = SessionLocal()
        calc = Calculation(
            category=category,
            formula=formula.replace("_", " ").title(),
            inputs=json.dumps(data),
            result=result,
        )
        db.add(calc)
        db.commit()
        db.close()
        history = SessionLocal().query(Calculation).order_by(Calculation.timestamp.desc()).all()
        return templates.TemplateResponse("index.html", {
            "request": request,
            "history": history,
            "result": result,
            "formula": formula.replace("_", " ").title(),
            "category": category,
        })
    except Exception as e:
        history = SessionLocal().query(Calculation).order_by(Calculation.timestamp.desc()).all()
        return templates.TemplateResponse("index.html", {
            "request": request,
            "history": history,
            "error": str(e),
        })


@app.post("/clear")
async def clear_history():
    db = SessionLocal()
    db.query(Calculation).delete()
    db.commit()
    db.close()
    return RedirectResponse("/", status_code=303)
