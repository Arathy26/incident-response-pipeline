"""Central app configuration. Loads settings from environment variables.

Tip: install `pydantic-settings` and define a Settings class here so every
module imports config from ONE place instead of calling os.getenv everywhere.
"""
import os

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/incidents.db")
