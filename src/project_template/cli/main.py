"""Command-line entry point."""

from __future__ import annotations

import importlib
from types import ModuleType

import typer
from rich.console import Console

from project_template import __version__, greet, telemetry

app = typer.Typer(no_args_is_help=True, add_completion=False)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        # Plain print: machine-readable, no Rich number colouring under FORCE_COLOR.
        typer.echo(__version__)
        raise typer.Exit


def _need(extra: str, module: str) -> ModuleType:
    """Import an optional module or exit 3 with the install line for uv and pip."""
    try:
        return importlib.import_module(module)
    except ImportError as exc:
        spec = f"project-template[{extra}]"
        typer.echo(
            f"This command needs the '{extra}' extra. Install it with:\n"
            f'  uv tool install "{spec}"\n  pip install "{spec}"',
            err=True,
        )
        raise typer.Exit(code=3) from exc


@app.callback()
def main(
    version: bool = typer.Option(
        False,
        "--version",
        callback=_version_callback,
        is_eager=True,
        help="Print the version and exit.",
    ),
) -> None:
    """project-template command line."""
    telemetry.setup()


@app.command()
def hello(name: str = typer.Argument("world", help="Who to greet.")) -> None:
    """Print a greeting. Example command; replace with real ones."""
    try:
        with telemetry.span("cli.hello", {"surface": "cli", "cli.command": "hello"}):
            message = greet(name)
        console.print(message)
    except ValueError as exc:
        console.print(f"[red]error:[/red] {exc}")
        raise typer.Exit(code=2) from exc


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", help="Interface to bind. Loopback by default."),
    port: int = typer.Option(8000, help="Port to listen on."),
) -> None:
    """Run the HTTP adapter with uvicorn (needs the api extra)."""
    uvicorn = _need("api", "uvicorn")
    rest = _need("api", "project_template.rest.app")
    uvicorn.run(rest.create_app(), host=host, port=port)


@app.command()
def mcp() -> None:
    """Run the MCP server over stdio (needs the mcp extra)."""
    server = _need("mcp", "project_template.mcp_server.server")
    server.build_server().run("stdio")


@app.command()
def tui(
    light: bool = typer.Option(False, "--light", help="Start in the light theme."),
) -> None:
    """Open the terminal UI (needs the tui extra)."""
    screen = _need("tui", "project_template.tui.app")
    screen.build_app(light=light).run()


if __name__ == "__main__":
    app()
