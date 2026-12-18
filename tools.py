"""The calculator functions, described once for both Grok and MCP.

`TOOLS` holds a JSON-schema description of each function; `call_tool` runs one
by name. `ask_grok.py` hands the descriptions to the Grok API, and
`mcp_server.py` serves the same functions over MCP.
"""
from __future__ import annotations

from floorplan_area import (
    DEFAULT_WALL_IN,
    conditioned_area_sqft,
    finished_span,
    format_length,
    parse_length,
    room_report,
)

_LENGTH = "a length such as 14'-0\", 12' 6 1/2\", 150\" or 12.5'"

TOOLS = [
    {
        "name": "room_size",
        "description": "Size of a room between its finished wall faces, from dimensions measured wall-centerline to wall-centerline.",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Room name"},
                "width": {"type": "string", "description": f"Centerline width: {_LENGTH}"},
                "depth": {"type": "string", "description": f"Centerline depth: {_LENGTH}"},
                "wall": {"type": "string", "description": 'Wall thickness (default 6")'},
            },
            "required": ["name", "width", "depth"],
        },
    },
    {
        "name": "clear_span",
        "description": "Clear distance between two finished wall faces, from one centerline dimension and the two wall thicknesses.",
        "parameters": {
            "type": "object",
            "properties": {
                "centerline": {"type": "string", "description": f"Centerline distance: {_LENGTH}"},
                "wall_a": {"type": "string", "description": 'Thickness of the first wall (default 6")'},
                "wall_b": {"type": "string", "description": 'Thickness of the second wall (default 6")'},
            },
            "required": ["centerline"],
        },
    },
    {
        "name": "conditioned_area",
        "description": "Floor area in square feet to the outside face of the exterior walls, from the building outline drawn down the middle of those walls.",
        "parameters": {
            "type": "object",
            "properties": {
                "outline_feet": {
                    "type": "array",
                    "description": "Corner points of the centerline outline in order, each [x, y] in feet",
                    "items": {"type": "array", "items": {"type": "number"}, "minItems": 2, "maxItems": 2},
                    "minItems": 3,
                },
                "exterior_wall": {"type": "string", "description": 'Exterior wall thickness (default 6")'},
            },
            "required": ["outline_feet"],
        },
    },
]


def _wall(value: str | None) -> float:
    return parse_length(value) if value else DEFAULT_WALL_IN


def call_tool(name: str, arguments: dict) -> dict:
    """Run one tool. Bad input comes back as {"error": ...} so a model can correct itself."""
    try:
        if name == "room_size":
            return room_report(
                arguments["name"], parse_length(arguments["width"]), parse_length(arguments["depth"]), _wall(arguments.get("wall"))
            )
        if name == "clear_span":
            span = finished_span(parse_length(arguments["centerline"]), _wall(arguments.get("wall_a")), _wall(arguments.get("wall_b")))
            return {"clear_span": format_length(span), "clear_span_inches": round(span, 4)}
        if name == "conditioned_area":
            points = [(float(x) * 12, float(y) * 12) for x, y in arguments["outline_feet"]]
            return {"conditioned_area_sqft": round(conditioned_area_sqft(points, _wall(arguments.get("exterior_wall"))), 2)}
        return {"error": f"unknown tool: {name}"}
    except (KeyError, TypeError, ValueError) as problem:
        return {"error": f"{type(problem).__name__}: {problem}"}
