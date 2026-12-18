"""Serve the floor-plan calculator over MCP (stdio).

Any MCP client can use it. For Grok Build, this repo ships .grok/config.toml,
so starting `grok` in this folder picks the server up.

    pip install mcp
    python mcp_server.py
"""
from __future__ import annotations

try:  # mcp 2.x
    from mcp.server.mcpserver import MCPServer
except ImportError:  # mcp 1.x, where the same class is called FastMCP
    from mcp.server.fastmcp import FastMCP as MCPServer

from tools import call_tool

server = MCPServer("floorplan-area-check")


@server.tool()
def room_size(name: str, width: str, depth: str, wall: str = '6"') -> dict:
    """Size of a room between its finished wall faces.

    width and depth are measured wall-centerline to wall-centerline and written
    like 14'-0", 12' 6 1/2", 150" or 12.5'. wall is the wall thickness.
    """
    return call_tool("room_size", {"name": name, "width": width, "depth": depth, "wall": wall})


@server.tool()
def clear_span(centerline: str, wall_a: str = '6"', wall_b: str = '6"') -> dict:
    """Clear distance between two finished wall faces, from one centerline dimension."""
    return call_tool("clear_span", {"centerline": centerline, "wall_a": wall_a, "wall_b": wall_b})


@server.tool()
def conditioned_area(outline_feet: list[list[float]], exterior_wall: str = '6"') -> dict:
    """Floor area in square feet to the outside face of the exterior walls.

    outline_feet is the building outline drawn down the middle of the exterior
    walls: corner points in order, each [x, y] in feet.
    """
    return call_tool("conditioned_area", {"outline_feet": outline_feet, "exterior_wall": exterior_wall})


if __name__ == "__main__":
    server.run()
