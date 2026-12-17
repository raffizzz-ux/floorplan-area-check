# floorplan-area-check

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

This is arithmetic only. It does not decide which spaces count as conditioned;
check the rules that apply to your project.

## Tests

```
python -m unittest -v
```

Python 3.9+, standard library only.
