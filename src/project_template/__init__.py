"""project_template: replace this docstring with what the project does.

The package root is the public Python API. Everything in ``__all__`` is supported;
the CLI, HTTP, MCP and terminal UI adapters call these names and nothing deeper.
"""

from project_template.__about__ import __version__
from project_template.core.greeting import greet

__all__ = ["__version__", "greet"]
