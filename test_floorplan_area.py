import unittest

from floorplan_area import (
    conditioned_area_sqft,
    finished_span,
    format_length,
    offset_polygon,
    parse_length,
    polygon_area_sqft,
    room_report,
)

FT = 12


class LengthTest(unittest.TestCase):
    def test_parse(self):
        self.assertEqual(parse_length("12'-6\""), 150)
        self.assertEqual(parse_length("12' 6 1/2\""), 150.5)
        self.assertEqual(parse_length('150"'), 150)
        self.assertEqual(parse_length("12.5'"), 150)
        self.assertEqual(parse_length("150"), 150)
        self.assertEqual(parse_length('3/4"'), 0.75)

    def test_parse_rejects_junk(self):
        for bad in ("", "abc", "12 ft"):
            with self.assertRaises(ValueError):
                parse_length(bad)

    def test_format(self):
        self.assertEqual(format_length(150), "12'-6\"")
        self.assertEqual(format_length(150.5), "12'-6 1/2\"")
        self.assertEqual(format_length(143.99), "12'-0\"")


class WallTest(unittest.TestCase):
    def test_finished_span(self):
        self.assertEqual(finished_span(14 * FT), 14 * FT - 6)
        self.assertEqual(finished_span(14 * FT, 6, 4.5), 14 * FT - 5.25)
        with self.assertRaises(ValueError):
            finished_span(5, 6, 6)

    def test_room_report(self):
        report = room_report("Bedroom", 14 * FT, 12 * FT)
        self.assertEqual(report["finished_width"], "13'-6\"")
        self.assertEqual(report["finished_depth"], "11'-6\"")
        self.assertEqual(report["finished_area_sqft"], 155.25)
        self.assertEqual(report["centerline_area_sqft"], 168.0)


class AreaTest(unittest.TestCase):
    def test_rectangle_to_exterior_face(self):
        outline = [(0, 0), (40 * FT, 0), (40 * FT, 30 * FT), (0, 30 * FT)]
        self.assertAlmostEqual(conditioned_area_sqft(outline), 40.5 * 30.5)
        self.assertAlmostEqual(conditioned_area_sqft(list(reversed(outline))), 40.5 * 30.5)

    def test_l_shape(self):
        # 40 x 30 ft with a 20 x 10 ft notch out of one corner, centerlines
        outline = [(0, 0), (40 * FT, 0), (40 * FT, 20 * FT), (20 * FT, 20 * FT), (20 * FT, 30 * FT), (0, 30 * FT)]
        self.assertAlmostEqual(polygon_area_sqft(outline), 1000)
        # exterior faces: 40.5 x 30.5 less a 20 x 10 notch
        self.assertAlmostEqual(conditioned_area_sqft(outline), 40.5 * 30.5 - 20 * 10)

    def test_inward_offset(self):
        outline = [(0, 0), (120, 0), (120, 120), (0, 120)]
        self.assertAlmostEqual(polygon_area_sqft(offset_polygon(outline, -3)), 114 * 114 / 144)

    def test_bad_polygons(self):
        with self.assertRaises(ValueError):
            offset_polygon([(0, 0), (1, 1)], 1)
        with self.assertRaises(ValueError):
            offset_polygon([(0, 0), (1, 1), (2, 2)], 1)


if __name__ == "__main__":
    unittest.main()
