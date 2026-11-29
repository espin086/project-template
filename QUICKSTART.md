# Quickstart

From a new copy of this template to a running application, in minutes. Each stage ends with
one command that proves it worked, and the output you should see.

Stages 1 and 2 are here. Stage 3 (see a trace) arrives with the observability work, and
stages 4 and 5 (deploy, then verify and tear down) arrive with the cloud deploy changes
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
