R2-74   /   DESKTOP CRADLE                                   REV A
Fit and print notes   •   All dimensions in millimeters

Use this as a gravity-held cradle for an empty, unpowered gimbal on a
level desk. There are no retaining screws. Lift the assembly out before
carrying the stand. This design cannot restrain thrust or powered loads.

PRINT THE SMALL GAUGE FIRST

1. Slice R2-74_Fit_Check.stl flat, with the four raised tabs facing up.
   Use the same printer, material and settings as the full stand.
   The gauge is 89 mm across and 8.4 mm high. It checks the seat only.

2. With power disconnected, support the gimbal by its fixed outer frame.
   Slip the gauge up from underneath, with the raised tabs facing the
   frame. Keep the lower servo and wires through the open center. The
   two closely spaced tabs at each end belong under the two broad curved
   ends of the fixed frame. Use the preview as an orientation guide.

3. Check that all four flat ledges contact the underside at the same time.
   The tabs should sit outside the frame with a little play. The gauge
   should slip back off freely. If it catches, check orientation, cable
   routing and print burrs first. Avoid forcing the servo arms or links.

4. Measure down from the seating surface to your lowest hanging part.
   There is 62.1 mm to the desk at the center. Leave a visible gap for
   the lower horn and any cable loops. The gauge alone cannot check this.

PRINT THE STAND

Use R2-74_Stand.stl at 100% with the broad circular foot flat on the bed.
Suggested first print in PLA with a 0.4 mm nozzle, 0.20 mm layers, three
walls, four top and bottom layers, and 20% infill. Supports should be
unnecessary. Check the slicer preview and the 114 mm base diameter.
Print one piece. No glue, added hardware or modifications to the gimbal.

Lower the empty assembly straight down as for the gauge. Keep leads
loose between the posts and clear of the feet. Check for rocking, contact
with the desk, and anything touching the lower assembly. Only the fixed
outer frame should rest on the ledges. Reposition if the frame twists.

DESIGN NOTES

• Foot diameter 114 mm. Total height 68.5 mm. Seat height 62.1 mm.
• The CAD radius of the fixed frame is about 36.85 mm. The locating tabs
  follow a 37.50 mm radius, allowing 0.65 mm nominal clearance per side.
• The original files are separate. The STEP solid imports into Siemens NX.
  To regenerate the stand and gauge, run stand.py with Python and CadQuery
  2.7. Change radial_gap in small increments for fit. Change seat for
  height. Keep the gauge and stand at matching settings. Regeneration
  overwrites the STL and STEP outputs in the script folder.
• Both STL files passed closed-mesh checks. The STEP reimported as one
  valid solid. With the original parts aligned at their common origin,
  a simulated 0.02 mm downward offset contacted all four seats. A 0.02 mm
  lift cleared them. No stand intersections appeared with the inner frame
  and sleeve in a 5 by 5 sample of angles from -5 to +5 degrees across
  the two axes. Sampling does not prove continuous clearance.
• Servos, horns, screws, links and wiring were absent from the three STL
  files. Their clearances are unverified. No physical test print yet.
