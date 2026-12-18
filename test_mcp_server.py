"""Starts mcp_server.py as a real stdio MCP server and calls it as a client."""
import asyncio
import json
import sys
import unittest
from pathlib import Path

try:
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
except ImportError:  # pragma: no cover
    ClientSession = None

HERE = Path(__file__).parent


@unittest.skipIf(ClientSession is None, "mcp package not installed")
class McpServerTest(unittest.TestCase):
    def test_list_and_call(self):
        async def run():
            params = StdioServerParameters(command=sys.executable, args=[str(HERE / "mcp_server.py")], cwd=str(HERE))
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    names = {tool.name for tool in (await session.list_tools()).tools}
                    area = await session.call_tool("conditioned_area", {"outline_feet": [[0, 0], [40, 0], [40, 30], [0, 30]]})
                    room = await session.call_tool("room_size", {"name": "Bedroom", "width": "14'", "depth": "12'"})
                    return names, json.loads(area.content[0].text), json.loads(room.content[0].text)

        names, area, room = asyncio.run(run())
        self.assertEqual(names, {"room_size", "clear_span", "conditioned_area"})
        self.assertEqual(area["conditioned_area_sqft"], 1235.25)
        self.assertEqual(room["finished_width"], "13'-6\"")


if __name__ == "__main__":
    unittest.main()
