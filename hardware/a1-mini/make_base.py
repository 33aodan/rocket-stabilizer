"""A1 mini base only, millimeters. Rebuild with CadQuery 2.7 in a copy of this directory."""
from pathlib import Path
import cadquery as cq
out=Path(__file__).resolve().parent
# Keep the 93 mm radius in the corners. Flatten the four sides for the bed.
r=cq.Workplane('XY').circle(93).extrude(5.5)
a=r.intersect(cq.Workplane("XY").rect(164,164).extrude(5.5)).edges('|Z').fillet(10)
a=a.cut(cq.Workplane('XY').circle(57.85).extrude(7)).edges('>Z').chamfer(1).edges('<Z').chamfer(.45)
def block(w,d,h,x,z,r):
    return cq.Workplane('XY',origin=(x,0,z)).box(w,d,h,centered=(True,True,False)).edges('|Z').fillet(r)
def turn(q,t):
    return q.rotate((0,0,0),(0,0,1),t)
# Use the existing 72 mm socket center radius and the original mating surfaces.
for t in (45,135,225,315):
    post=block(21.5,19,23,72,0,3).edges('>Z').chamfer(1.1)
    slot=block(14.6,10.6,22,72,4,.55)
    a=a.union(turn(post,t)).cut(turn(slot,t))
# Move the four clearance slots inward by 4 mm to leave 6.5 mm to each flat.
for t in (0,90,180,270):
    a=a.cut(turn(block(9,26,9,71,-1,4.3),t))
p=a.val()
assert p.isValid() and len(p.Solids())==1
p.exportStl(str(out/'Base_A1_Mini.stl'),tolerance=.02,angularTolerance=.06,relative=False)
p.exportStep(str(out/'Base_A1_Mini.step'))
