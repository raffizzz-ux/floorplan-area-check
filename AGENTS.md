# Working in this repo

A small floor-plan calculator with a Grok API front end and an MCP server.

- `floorplan_area.py` holds all the arithmetic. It uses the standard library only; keep it that way.
- `tools.py` describes the calculator functions once. `ask_grok.py` (Grok function calling) and `mcp_server.py` (MCP) both use it, so a new function is added in `tools.py` first.
- Lengths are inches inside the code and feet-inches text at the edges (`parse_length`, `format_length`).
- Never compute wall-thickness or area figures by hand in an answer. Use the `floorplan` MCP tools (`room_size`, `clear_span`, `conditioned_area`) and report their numbers.

## Checks

Run before finishing any change:

```
python -m unittest -v
```

All tests must pass. The Grok API tests use a local stand-in server, so no key is needed.
