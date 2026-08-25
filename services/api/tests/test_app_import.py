from fastapi import FastAPI

from app.main import app


def test_app_imports_as_fastapi_instance():
    assert isinstance(app, FastAPI)
    assert app.title == "Black Wings API"


def test_health_route_exists_as_non_business_route():
    paths = {route.path for route in app.routes}

    assert "/health" in paths
