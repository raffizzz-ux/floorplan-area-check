# floorplan-area-check

[![tests](https://github.com/raffizzz-ux/floorplan-area-check/actions/workflows/tests.yml/badge.svg)](https://github.com/raffizzz-ux/floorplan-area-check/actions/workflows/tests.yml)

Floor-plan arithmetic that takes wall thickness into account.

Plans are often sketched as single lines down the middle of each wall. Read
straight off those lines, every room looks bigger than it will be built and
the building looks smaller than it will be measured. This module does the two
corrections:

- **Room size** between the finished wall faces (half of each wall comes off
  the centerline dimension).
- **Conditioned floor area** to the outside face of the exterior walls (the
  centerline outline is pushed outward by half the exterior wall).

```python
from floorplan_area import room_report, conditioned_area_sqft

FT = 12
room_report("Bedroom", 14 * FT, 12 * FT)
# {'room': 'Bedroom', 'finished_width': '13\'-6"', 'finished_depth': '11\'-6"',
#  'finished_area_sqft': 155.25, 'centerline_area_sqft': 168.0}

conditioned_area_sqft([(0, 0), (40*FT, 0), (40*FT, 30*FT), (0, 30*FT)])
# 1235.25   (40.5 ft x 30.5 ft, not 1200)
```

From a terminal:

```
python floorplan_area.py Bedroom "14'-0\"" "12'-6\"" --wall "6\""
```

Lengths are inches; `parse_length` reads `12'-6"`, `12' 6 1/2"`, `150"` and
`12.5'`. The wall thickness defaults to 6 inches and can be set per call.
Outlines can be any simple polygon, in either winding direction.

## Ask Grok (function calling)

`ask_grok.py` puts Grok in front of the calculator. Grok is given the functions
as tools through the Grok Responses API, picks the ones a question needs, and
the script runs them locally and hands the results back. Grok writes the
answer; the numbers come from the calculator, not from the model.

```
export XAI_API_KEY=your_key
python ask_grok.py --show-tools "A bedroom is 14 ft by 12 ft 6 in on the centerlines. What is its real size?"
```

`--show-tools` prints each call Grok made. The model defaults to `grok-4.7`
(`--model` or `GROK_MODEL` to change it) and the API address to
`https://api.grok.com/v1` (`GROK_API_BASE` to change it). Standard library only.

### A real run

This was run against the live Grok API (`grok-4.7`) on December 17, 2026, by
the repo's "live Grok run" action
([run 3](https://github.com/raffizzz-ux/floorplan-area-check/actions/runs/50196969542)):

```
Q: A bedroom is 14 ft by 12 ft 6 in measured on the wall centerlines, with 6 inch walls.
   What is its real finished size and area?

[tool] room_size({"name": "bedroom", "width": "14'", "depth": "12' 6\"", "wall": "6\""})
       -> {"room": "bedroom", "finished_width": "13'-6\"", "finished_depth": "12'-0\"",
           "finished_area_sqft": 162.0, "centerline_area_sqft": 175.0}

Bedroom finished size: 13'-6" by 12'-0"
Finished area: 162.0 sq ft
```

Grok chose the tool and filled in its arguments from the question; the
dimensions and area came back from the calculator. Anyone with a key can repeat
it from the Actions tab ("live Grok run" > "Run workflow").

## MCP server and Grok Build

`mcp_server.py` serves the same three functions (`room_size`, `clear_span`,
`conditioned_area`) over MCP, so an agent can use them as tools.

```
pip install mcp
python mcp_server.py
```

For [Grok Build](https://docs.grok.com/build/features/mcp-servers) nothing else
is needed: the repo ships a project-scoped `.grok/config.toml`, so starting
`grok` in this folder loads the server, and `AGENTS.md` tells the agent how to
work here. Any other MCP client can start it with `python mcp_server.py`.

This is arithmetic only. It does not decide which spaces count as conditioned;
check the rules that apply to your project.

## Tests

```
python -m unittest -v
```

Python 3.9+. Everything is standard library except `mcp_server.py`, which needs
the `mcp` package. The Grok API tests run against a local stand-in server and
the MCP test starts the real server, so no API key is needed to run them.
