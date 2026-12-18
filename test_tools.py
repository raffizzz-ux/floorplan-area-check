import unittest

from tools import TOOLS, call_tool


class ToolsTest(unittest.TestCase):
    def test_room_size(self):
        result = call_tool("room_size", {"name": "Bedroom", "width": "14'-0\"", "depth": "12'-6\""})
        self.assertEqual(result["finished_width"], "13'-6\"")
        self.assertEqual(result["finished_depth"], "12'-0\"")
        self.assertEqual(result["finished_area_sqft"], 162.0)

    def test_clear_span_with_two_wall_sizes(self):
        result = call_tool("clear_span", {"centerline": "10'", "wall_a": '6"', "wall_b": '4 1/2"'})
        self.assertEqual(result["clear_span_inches"], 114.75)
        self.assertEqual(result["clear_span"], "9'-6 3/4\"")

    def test_conditioned_area(self):
        result = call_tool("conditioned_area", {"outline_feet": [[0, 0], [40, 0], [40, 30], [0, 30]]})
        self.assertEqual(result["conditioned_area_sqft"], 1235.25)

    def test_errors_come_back_as_data(self):
        self.assertIn("error", call_tool("room_size", {"name": "x", "width": "wide", "depth": "12'"}))
        self.assertIn("error", call_tool("room_size", {"name": "x"}))
        self.assertIn("error", call_tool("nope", {}))

    def test_every_description_has_a_schema(self):
        for tool in TOOLS:
            self.assertEqual(tool["parameters"]["type"], "object")
            self.assertTrue(set(tool["parameters"]["required"]) <= set(tool["parameters"]["properties"]))


if __name__ == "__main__":
    unittest.main()
