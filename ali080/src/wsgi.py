"""Production entry point: waitress-serve wsgi:app"""
from app import create_app

app = create_app()