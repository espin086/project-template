"""Terminal UI adapter over Textual. One control per public callable; no logic here.

Colors live in ``theme.py`` and layout in ``app.tcss``. Practices: ``docs/TUI.md``.
"""

from __future__ import annotations

from typing import ClassVar

from textual import on, work
from textual.app import App, ComposeResult
from textual.binding import Binding, BindingType
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import Button, Footer, Header, Input, Label, Static

from project_template import __version__, greet, telemetry
from project_template.tui.theme import DARK, HOUSE_DARK, HOUSE_LIGHT, LIGHT

HELP = """\
Enter      Greet the name in the field
Ctrl+L     Clear the field and the result
Ctrl+T     Switch between the dark and light theme
Ctrl+P     Open the command palette
F1         Show this help
Ctrl+Q     Quit"""


class HelpScreen(ModalScreen[None]):
    """The key list, over the page. Escape closes it."""

    BINDINGS: ClassVar[list[BindingType]] = [Binding("escape,f1", "dismiss", "Close")]

    def compose(self) -> ComposeResult:
        yield Static(HELP, id="help", markup=False)

    def on_mount(self) -> None:
        panel = self.query_one("#help", Static)
        panel.border_title = "Keys"
        panel.border_subtitle = "Esc to close"


class Hero(Vertical):
    """The block that names the app. One per screen."""

    def compose(self) -> ComposeResult:
        yield Label(TuiApp.TITLE, id="hero-title")
        yield Label("One tested library behind every surface.", id="hero-tagline")


class TuiApp(App[None]):
    """The terminal screen. Replace the example form with real controls."""

    TITLE = "project-template"
    SUB_TITLE = f"v{__version__}"
    CSS_PATH = "app.tcss"
    AUTO_FOCUS = "#name"
    BINDINGS: ClassVar[list[BindingType]] = [
        Binding("ctrl+l", "clear", "Clear"),
        Binding("ctrl+t", "toggle_theme", "Theme"),
        Binding("f1", "help", "Help"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.register_theme(HOUSE_DARK)
        self.register_theme(HOUSE_LIGHT)
        self.theme = DARK

    def compose(self) -> ComposeResult:
        yield Header()
        with VerticalScroll(id="page"):
            yield Hero(id="hero")
            with Vertical(id="form", classes="card"):
                yield Label("Name", classes="field-label")
                yield Input(placeholder="Who to greet", id="name")
                with Horizontal(classes="actions"):
                    yield Button("Greet", id="greet", variant="primary")
                    yield Button("Clear", id="clear")
            yield Static("Type a name and press Enter.", id="result", classes="card", markup=False)
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#form").border_title = "Greeting"
        self.query_one("#result").border_title = "Result"

    @on(Input.Submitted, "#name")
    @on(Button.Pressed, "#greet")
    def submit(self) -> None:
        """Hand the field's value to the worker. The event loop never waits on the library."""
        self.run_greet(self.query_one("#name", Input).value)

    @work(thread=True, exclusive=True)
    def run_greet(self, name: str) -> None:
        """Call the public API off the event loop and post the answer back to it."""
        try:
            with telemetry.span("tui.greet", {"surface": "tui", "tui.action": "greet"}):
                message = greet(name)
        except ValueError as exc:
            self.call_from_thread(self.show_result, str(exc), "-error", "Error")
        else:
            self.call_from_thread(self.show_result, message, "-ok", "Result")

    def show_result(self, text: str, state: str, title: str) -> None:
        """Put one answer in the result card. ``state`` is the CSS class that colors it."""
        result = self.query_one("#result", Static)
        result.remove_class("-ok", "-error")
        result.add_class(state)
        result.border_title = title
        result.update(text)

    @on(Button.Pressed, "#clear")
    def action_clear(self) -> None:
        """Empty the field and reset the result card."""
        self.query_one("#name", Input).clear()
        self.query_one("#name", Input).focus()
        result = self.query_one("#result", Static)
        result.remove_class("-ok", "-error")
        result.border_title = "Result"
        result.update("Type a name and press Enter.")

    def action_toggle_theme(self) -> None:
        """Switch between the two standard themes."""
        self.theme = LIGHT if self.theme == DARK else DARK

    def action_help(self) -> None:
        """Open the key list."""
        self.push_screen(HelpScreen())


def build_app(*, light: bool = False) -> TuiApp:
    """Build the app. Nothing runs until the caller calls ``run()``."""
    telemetry.setup()
    app = TuiApp()
    app.theme = LIGHT if light else DARK
    return app
