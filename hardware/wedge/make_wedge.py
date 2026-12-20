"""IMU reference wedge, mm. CadQuery 2.7. One wedge fits both Rev B round-end cases."""
from pathlib import Path
from math import sin, cos, tan, radians, sqrt
import cadquery as cq
out = Path(__file__).resolve().parent
angle = 5.0
a = radians(angle)
height = 8.0
half = 55.0
slope = tan(a)
# Plane coordinates: case axis tilts to the left (low end) around the Y direction.
plane=cq.Plane(origin=(0,0,height), xDir=(cos(a),0,sin(a)), normal=(-sin(a),0,cos(a)))
def new():return cq.Workplane(plane)
# Straight, unobstructed middle of each end for measuring the as-printed rise.
body=(cq.Workplane('XY').rect(2*half,108).extrude(22).edges('|Z').fillet(27)
      .cut(new().rect(160,160).extrude(35)))
# Opening saves material. Arrow in the opening points down the slope.
body=body.cut(cq.Workplane('XY').center(-7.5,0).circle(21).extrude(22))
arrow=[(-24,0),(-6,-11),(-6,-5),(17,-5),(17,5),(-6,5),(-6,11)]
body=body.union(cq.Workplane('XY').polyline(arrow).close().extrude(22).cut(new().rect(160,160).extrude(35)))
# Two angled stops form a shallow V. Rings of both diameters meet both stops.
# Each inside edge is exactly 50 mm from the large ring's centre.
for sign in (-1,1):
    # point = unit outward normal * radius plus tangent * along-stop distance
    def xy(r,s):
        return (-cos(radians(30))*r + .5*s, sign*(.5*r+cos(radians(30))*s))
    pts=[xy(r,s) for r,s in [(50,-14),(54,-14),(54,9),(50,9)]]
    rail=(new().polyline(pts).close().extrude(4).edges(cq.selectors.ParallelDirSelector(plane.zDir)).fillet(1.1)
          .edges(cq.selectors.DirectionMinMaxSelector(plane.zDir,True)).chamfer(.4))
    body=body.union(rail)
obj=body.val()
assert obj.isValid() and len(obj.Solids())==1
base=str(out/'IMU_Wedge_5deg')
obj.exportStl(base+'.stl',tolerance=.015,angularTolerance=.055,relative=False)
obj.exportStep(base+'.step')
print('Size',obj.BoundingBox().xlen,obj.BoundingBox().ylen,obj.BoundingBox().zlen)
print('Solid volume cm3',obj.Volume()/1000,'edge heights',height-half*slope,height+half*slope)
