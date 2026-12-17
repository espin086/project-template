# Quickstart

From a new copy of this template to a running application, in minutes. Each stage ends with
one command that proves it worked, and the output you should see.

Stages 1 to 3 are here. Stages 4 and 5 (deploy, then verify and tear down) arrive with the cloud deploy changes
0003 and 0004.

## Stage 1: Create

Make your copy with the "Use this template" button on GitHub, or clone it, then rename it.
You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/espin086/project-template my-project
cd my-project
python scripts/rename.py my-project
uv sync --locked --all-extras
uv run my-project --version
```

Expected output:

```text
0.1.0
```

## Stage 2: Run locally

```bash
uv run my-project hello JJ
```

Expected output:

```text
Hello, JJ.
```

Then start the HTTP adapter and ask it for its health:

```bash
uv run my-project serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

Then open the terminal UI. It needs an interactive terminal:

```bash
uv run my-project tui
```

Type `JJ` and press Enter. Expected in the Result card:

```text
Hello, JJ.
```

Ctrl+T switches between the dark and light theme, F1 lists the keys and Ctrl+Q quits. The colors
and the practices behind the screen are in [docs/TUI.md](docs/TUI.md).

Before designing a new interface, read the [UI/UX reference guide](docs/UI-UX.md) for the
shared UI/UX template, design system and sample screen (repository access required).

## Stage 3: See a trace

Needs Docker for the local Grafana stack, and the `otel` extra (already installed by the
`--all-extras` of stage 1). The full explanation is in [docs/OBSERVABILITY.md](docs/OBSERVABILITY.md).

```bash
docker compose --profile observability up -d lgtm
OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 uv run my-project serve --port 8000
curl -s http://127.0.0.1:8000/healthz
```

Expected output of `curl`:

```text
{"status":"ok"}
```

Then open <http://127.0.0.1:3000>, go to Explore, choose the Tempo data source and find the span
`http.GET /healthz` for service `project-template`.
