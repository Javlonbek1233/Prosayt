from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="templates")


def page(name: str, title: str, request: Request):
    return templates.TemplateResponse(name, {"request": request, "title": title})


@router.get("/landing", response_class=HTMLResponse)
def landing(request: Request):
    return page("landing.html", "Ocean Nexus — Premium Futuristic Platform", request)


@router.get("/login", response_class=HTMLResponse)
def login(request: Request):
    return page("login.html", "Login — Ocean Nexus", request)


@router.get("/register", response_class=HTMLResponse)
def register(request: Request):
    return page("register.html", "Register — Ocean Nexus", request)


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request):
    return page("dashboard.html", "Dashboard — Ocean Nexus", request)


@router.get("/analytics", response_class=HTMLResponse)
def analytics(request: Request):
    return page("analytics.html", "Analytics — Ocean Nexus", request)


@router.get("/settings", response_class=HTMLResponse)
def settings(request: Request):
    return page("settings.html", "Settings — Ocean Nexus", request)


@router.get("/profile", response_class=HTMLResponse)
def profile(request: Request):
    return page("profile.html", "Profile — Ocean Nexus", request)


@router.get("/contact", response_class=HTMLResponse)
def contact(request: Request):
    return page("contact.html", "Contact — Ocean Nexus", request)


@router.get("/admin", response_class=HTMLResponse)
def admin(request: Request):
    return page("admin.html", "Admin Panel — Ocean Nexus", request)
