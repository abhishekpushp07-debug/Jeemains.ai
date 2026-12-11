"""Wit Cards routes live in importer.py (one module, so the CLI and the API share the checker)."""
from features.witcards.importer import router  # noqa: F401
