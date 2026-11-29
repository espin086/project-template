"""The terminal UI calls the public API, shows its answer and survives bad input."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable

import pytest
from textual.pilot import Pilot
from textual.widgets import Input, Static

from project_template import greet, telemetry
from project_template.tui.app import HelpScreen, TuiApp, build_app
from project_template.tui.theme import DARK, LIGHT


def _drive(steps: Callable[[TuiApp, Pilot[None]], Awaitable[None]], *, light: bool = False) -> None:
    """Run ``steps`` against a headless app. Plain asyncio: no test plugin needed."""

    async def go() -> None:
        app = build_app(light=light)
        async with app.run_test(size=(100, 32)) as pilot:
            await steps(app, pilot)

    asyncio.run(go())


async def _submit(app: TuiApp, pilot: Pilot[None], text: str) -> Static:
    app.query_one("#name", Input).value = text
    await pilot.press("enter")
    await pilot.pause()
    await app.workers.wait_for_complete()
    await pilot.pause()
    return app.query_one("#result", Static)


def test_enter_shows_the_librarys_answer() -> None:
    """Scenario: A submitted name shows the library's answer."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        result = await _submit(app, pilot, "JJ")
        assert str(result.render()) == greet("JJ")
        assert result.has_class("-ok")
        assert not result.has_class("-error")

    _drive(steps)


def test_the_greet_button_does_the_same_as_enter() -> None:
    """Scenario: The button and the Enter key share one handler."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        app.query_one("#name", Input).value = "Ada"
        await pilot.click("#greet")
        await pilot.pause()
        await app.workers.wait_for_complete()
        await pilot.pause()
        assert str(app.query_one("#result", Static).render()) == greet("Ada")

    _drive(steps)


def test_invalid_input_is_shown_as_an_error_and_the_app_keeps_running() -> None:
    """Scenario: Invalid input is an error state, not a crash."""
    with pytest.raises(ValueError) as refused:
        greet("  ")

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        result = await _submit(app, pilot, "  ")
        assert str(result.render()) == str(refused.value)
        assert result.has_class("-error")
        assert result.border_title == "Error"
        result = await _submit(app, pilot, "JJ")
        assert result.has_class("-ok")
        assert not result.has_class("-error")

    _drive(steps)


def test_user_text_is_never_read_as_markup() -> None:
    """Scenario: Text that looks like markup is shown as typed."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        result = await _submit(app, pilot, "[bold]JJ[/nope]")
        assert str(result.render()) == greet("[bold]JJ[/nope]")

    _drive(steps)


def test_clear_resets_the_field_and_the_result() -> None:
    """Scenario: Clear returns the screen to its first state."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await _submit(app, pilot, "JJ")
        await pilot.press("ctrl+l")
        await pilot.pause()
        result = app.query_one("#result", Static)
        assert app.query_one("#name", Input).value == ""
        assert not result.has_class("-ok")
        assert app.focused is app.query_one("#name", Input)

    _drive(steps)


def test_the_app_starts_in_the_standard_dark_theme_and_toggles() -> None:
    """Scenario: One key switches between the two standard themes."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == DARK
        await pilot.press("ctrl+t")
        assert app.theme == LIGHT
        await pilot.press("ctrl+t")
        assert app.theme == DARK

    _drive(steps)


def test_light_flag_starts_in_the_light_theme() -> None:
    """Scenario: The light theme can be chosen at start."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        assert app.theme == LIGHT

    _drive(steps, light=True)


def test_help_opens_as_a_modal_and_escape_closes_it() -> None:
    """Scenario: Help is a modal screen."""

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await pilot.press("f1")
        await pilot.pause()
        assert isinstance(app.screen, HelpScreen)
        await pilot.press("escape")
        await pilot.pause()
        assert not isinstance(app.screen, HelpScreen)

    _drive(steps)


def test_every_binding_in_the_footer_has_a_description() -> None:
    """Scenario: Every key the app binds is discoverable."""
    assert all(binding.description for binding in TuiApp.BINDINGS)  # type: ignore[union-attr]


def test_a_greeting_is_one_tui_span_without_the_name(monkeypatch: pytest.MonkeyPatch) -> None:
    """Scenario: An action is traced and its input is not recorded."""
    seen: list[tuple[str, dict[str, object]]] = []
    real = telemetry.span

    def spy(name: str, attributes: dict[str, object] | None = None, **kwargs: object):  # type: ignore[no-untyped-def]
        seen.append((name, dict(attributes or {})))
        return real(name, attributes, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(telemetry, "span", spy)

    async def steps(app: TuiApp, pilot: Pilot[None]) -> None:
        await _submit(app, pilot, "JJ")

    _drive(steps)
    assert seen == [("tui.greet", {"surface": "tui", "tui.action": "greet"})]
    assert telemetry.allowed(seen[0][1]) == seen[0][1]
