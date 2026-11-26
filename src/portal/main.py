"""Ponto de entrada: `uvicorn portal.main:app --app-dir src --reload`."""

from portal.presentation.app import create_app

app = create_app()
