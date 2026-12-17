# Terminal UI

For the shared UI/UX template, design system and sample screen, start with the
[UI/UX reference guide](UI-UX.md). This page covers the Textual implementation and its themes.

The `tui` extra gives a project a full-screen terminal app built on
[Textual](https://textual.textualize.io/). It calls the same public functions as the CLI, the
HTTP API and the MCP server, so a person at a keyboard gets the same answers an agent or a
script gets.

Why use it: a screen with fields, key hints and visible errors is easier to hand to someone than
a list of flags, and it runs anywhere a terminal does, over SSH included. Every project made
from this template starts with the same colors, spacing and keys, so the screens look related
and a user who learned one already knows the next.

![The terminal UI in the dark theme](assets/tui-dark.svg)

![The terminal UI in the light theme](assets/tui-light.svg)

## Run it

```bash
uv run project-template tui            # dark theme
uv run project-template tui --light    # light theme
```

Without the extra the command exits 3 and prints the install lines for uv and pip.

| Key | Does |
|---|---|
| Enter | Greet the name in the field |
| Ctrl+L | Clear the field and the result |
| Ctrl+T | Switch between the dark and light theme |
| Ctrl+P | Open the command palette |
| F1 | Show the key list |
| Ctrl+Q | Quit |

## Where things live

| File | Holds | Rule |
|---|---|---|
| `src/project_template/tui/theme.py` | The two themes: every color, once | The only file with a hex color |
| `src/project_template/tui/app.tcss` | Layout, spacing, borders | Uses `$variables` only |
| `src/project_template/tui/app.py` | Widgets, key bindings, event handlers | Calls the package root; no logic |
| `tests/tui/` | Headless tests | No terminal, no network, no test plugin |

## Standard colors

Two themes, `house-dark` and `house-light`, share one set of roles. Style a widget by role and it
works in both.

| Role | Variable | Dark | Light | Use it for |
|---|---|---|---|---|
| Background | `$background` | `#0B0E14` | `#F5F6FA` | The page |
| Surface | `$surface` | `#131825` | `#FFFFFF` | Cards |
| Panel | `$panel` | `#1D2434` | `#E7EAF3` | Inputs, modals, anything raised above a card |
| Foreground | `$foreground` | `#D9DEEA` | `#1A1F2E` | Body text |
| Primary | `$primary` | `#8B9BFF` | `#3F4FD9` | Brand: titles, focus rings, the main button |
| Secondary | `$secondary` | `#2DD4E8` | `#0A7388` | Key hints, links, the cursor |
| Accent | `$accent` | `#F472B6` | `#B8246F` | One point of emphasis per screen at most |
| Success | `$success` | `#3DD68C` | `#0E7541` | A completed action |
| Warning | `$warning` | `#F5B544` | `#8A5800` | Needs attention, not broken |
| Error | `$error` | `#FF6B7A` | `#C22538` | A refusal or a failure |

Every text role in the table reaches a contrast ratio of at least 4.5 to 1 (WCAG 2.1 AA for
normal text) on all three layers, in both themes. `tests/tui/test_theme.py` computes the ratio
for each of the 42 pairs and fails a color that falls short, so a rebrand cannot ship
unreadable text.

Textual derives the rest from these: `$primary-darken-1` to `-3`, `$primary-lighten-1` to `-3`,
`$primary-muted`, `$text-muted`, `$text-disabled`. Use those before adding a color.

To rebrand a project, change the hex values in `theme.py`. Nothing else needs to move.

## Look and feel

- **The card is the unit of layout.** A rounded border, a title on the border, padding `1 2`,
  one blank row between cards, 76 cells wide at most and centered. Give a new block the `card`
  class.
- **Three layers.** Page on `$background`, cards on `$surface`, controls and modals on `$panel`.
  Depth comes from the layer, never from a new color.
- **Focus is always visible.** A blurred border is `$border-blurred`; the focused card and
  control turn `$border` (the primary color).
- **State colors carry meaning only.** Green is a result, red is a refusal. Neither is used for
  decoration, and every state also changes the border title, so color is never the only signal.
- **One hero per screen** names the app. One primary button per card.
- **Every key is in the footer** with a short verb, and F1 lists them all.

## Practices

1. **Adapters hold no logic.** A handler reads a widget, calls a function from the package
   root and shows the answer. `tests/architecture/test_adapters.py` applies the same limits as
   the other adapters: no loops, no arithmetic, at most 12 statements per function, no import
   from `core/`.
2. **Never block the event loop.** Anything that calls the library runs in a worker:
   `@work(thread=True, exclusive=True)`, with the result posted back through
   `call_from_thread`. `exclusive=True` cancels the previous run when the user submits again.
3. **Styles in `.tcss`, loaded with `CSS_PATH`.** No inline `CSS` string, no `styles.x = ...`
   in Python. State is a CSS class (`-ok`, `-error`) that Python adds or removes.
4. **Colors in one module.** A hex value outside `theme.py` fails a test.
5. **User text is never markup.** Widgets that show input or library output are built with
   `markup=False`, so a name like `[bold]` is shown as typed and cannot break the screen.
6. **Errors are a state, not a crash.** A `ValueError` from the library goes to the result card
   and the app keeps running.
7. **Keys are declared, described and discoverable.** Each is a `Binding` with a description.
   Bindings that must work while a field has focus use Ctrl or a function key, because a
   focused input takes plain letters.
8. **Focus starts where the user types.** `AUTO_FOCUS` names the first field.
9. **Secondary views are screens.** Help is a `ModalScreen` closed with Escape, not a widget
   that is shown and hidden.
10. **Test headless.** `App.run_test()` gives a pilot that presses keys and clicks. The tests
    run it under `asyncio.run`, so no async test plugin is needed. After an action that starts
    a worker: `await pilot.pause()`, then `await app.workers.wait_for_complete()`.
11. **Trace actions, not input.** One span per action (`tui.greet`) with the surface and the
    action name. What the user typed is never an attribute.
12. **Respect the terminal.** Textual turns the app monochrome when `NO_COLOR` is set. Check a
    new screen at 80 by 24 as well as full size.

## Add a control for a new public function

1. Add the function to `core/` and export it from the package root (`__all__`).
2. Add its widgets in `compose()`, a handler that passes the input to a worker, and a worker
   that calls the function. Copy the `greet` trio.
3. Add a test in `tests/tui/test_app.py` that drives it with the pilot.

`tests/architecture/test_adapters.py` fails until every public callable is on every surface or
listed in `ADAPTER_EXEMPTIONS` with a reason.

## Develop

```bash
uv run textual run --dev src/project_template/tui/app.py:TuiApp   # live CSS reload
uv run textual console                                            # print() and logs
```

Both need `textual-dev`, which is not a dependency of the template: `uv pip install textual-dev`.

Refresh the screenshots above after a visual change with `App.save_screenshot()` under
`run_test()`.

## Further reading

Textual's own guide: [design and themes](https://textual.textualize.io/guide/design/),
[workers](https://textual.textualize.io/guide/workers/),
[testing](https://textual.textualize.io/guide/testing/),
[screens](https://textual.textualize.io/guide/screens/). The API names on this page were
checked against the installed Textual 8.2.8.
