# MCP server

The `mcp` extra exposes the public Python API to any MCP client over stdio. One tool per
public callable, named after the function; the description is the first line of its
docstring. Today that is `greet`. Remote transports and auth are out of scope.

Why use it: an agent can call the same functions the CLI and the HTTP adapter call, with no
glue code, and a bad argument comes back as a tool error instead of a crash.

## Run it

```bash
uvx --from "project-template[mcp] @ git+https://github.com/espin086/project-template" project-template mcp
```

The server speaks JSON-RPC on stdout, so nothing else is written there. Logs go to stderr.
Without the extra the command exits 3 and prints the install lines for uv and pip.

## Claude Code

```bash
claude mcp add project-template -- uvx --from "project-template[mcp] @ git+https://github.com/espin086/project-template" project-template mcp
```

Or in `.mcp.json`:

```json
{
  "mcpServers": {
    "project-template": {
      "command": "uvx",
      "args": ["--from", "project-template[mcp] @ git+https://github.com/espin086/project-template", "project-template", "mcp"]
    }
  }
}
```

## Codex

In `~/.codex/config.toml`:

```toml
[mcp_servers.project-template]
command = "uvx"
args = ["--from", "project-template[mcp] @ git+https://github.com/espin086/project-template", "project-template", "mcp"]
```

## Check it

```bash
claude mcp list
```

The server should show as connected and list the `greet` tool. A project built from this
template runs `scripts/rename.py`, which renames the distribution, the command and the server
name in these snippets.
