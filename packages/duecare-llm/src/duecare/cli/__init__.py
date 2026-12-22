"""duecare CLI entry point."""

from typer.main import get_command

from .cli import app, main

# Click view of the app, so `from duecare.cli import cli` gives a command
# and not the submodule of the same name.
cli = get_command(app)

__all__ = ["app", "cli", "main"]
