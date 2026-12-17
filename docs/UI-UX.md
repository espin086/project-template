# UI and UX template

Use [espin086/ui-ux-designs-](https://github.com/espin086/ui-ux-designs-) as the shared
UI/UX reference when designing an interface for a project made from this template.
The trailing hyphen is part of the repository name.

## Start here

- [Repository overview](https://github.com/espin086/ui-ux-designs-#readme): how to browse
  and run the designs.
- [Design system](https://github.com/espin086/ui-ux-designs-/blob/main/design-system/README.md):
  the shared visual guidance and
  [CSS tokens](https://github.com/espin086/ui-ux-designs-/blob/main/design-system/tokens.css).
- [Sample screen](https://github.com/espin086/ui-ux-designs-/tree/main/designs/01-sample-welcome):
  a starting point for a design and its notes.
- [Contribution guide](https://github.com/espin086/ui-ux-designs-/blob/main/CONTRIBUTING.md):
  how to propose and review a design change.

The UI/UX repository is private; these links require an account with access. It is a design
reference, not a package dependency or submodule. Cloning, installing, testing and running
this project do not fetch it. If you cannot access it, use the local guidance below and note
that the external reference was unavailable when documenting the design.

## Apply it to this project

Before changing an interface, review the relevant design and link it from the project issue
or OpenSpec change. Keep the project's decisions and any departures in that change so reviewers
can follow the intended behavior.

For a web interface, consult the shared design system and sample screen. For the terminal app,
follow [TUI.md](TUI.md): Textual themes live in `src/project_template/tui/theme.py`, and layouts
live in `src/project_template/tui/app.tcss`. The external CSS is not loaded by Textual; changes
to the terminal palette or behavior still follow this project's contribution and test workflow.

For repository presentation, use the local [README standard](README-STANDARD.md).
