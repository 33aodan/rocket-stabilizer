"""R2-74 desktop cradle, rev A. Units in mm. Run with Python and CadQuery 2.7.
Produces only the stand and the optional shallow fit gauge (no BPS parts).
The origin is the centre of the bottom face. Z points up.
"""
import cadquery as cq
import math
from pathlib import Path
out=Path(__file__).resolve().parent
# Adjust the pocket first. Keep the stock scale of the gimbal.
outer_radius=36.85
radial_gap=0.65
pocket=outer_radius+radial_gap
seat=62.1                  # table to underside of fixed frame
lip=6.4                    # rise above seat
angles=(22,-22,158,202)   # the fixed frame spans the X direction
foot_R=57
pad_inner=30.5
pad_outer=43.5
pad_width=13
assert 36.85 < pocket < pad_outer - 3
assert seat>40

def ring(ro,ri,z,bevel):
    return (cq.Workplane('XY').circle(ro).circle(ri).extrude(z)
          .edges('>Z').chamfer(bevel).edges('<Z').chamfer(.4))

def profile(r,w,h,f,z):
    # A rounded rectangle in a horizontal plane
    face=cq.Face.makeFromWires(cq.Workplane('XY').center(r,0).rect(w,h).val())
    return face.fillet2D(f,face.Vertices()).outerWire().translate((0,0,z))

def make(gauge):
    start=2 if gauge else seat
    body=ring(44.5,39.5,2,.4) if gauge else ring(foot_R,36.5,5.4,1.2)
    a=(pad_inner+pad_outer)/2
    w=pad_outer-pad_inner
    top=profile(a,w,pad_width,2.0,start-3.8 if not gauge else 0)
    end=profile(a,w,pad_width,2.0,start+lip)
    upright=cq.Workplane(obj=cq.Solid.makeLoft([top,end],ruled=True))
    if not gauge:
        bottom=profile(46.2,16.6,18,3,3.6)
        upright=upright.union(cq.Solid.makeLoft([bottom,top],ruled=True))
    # Trim just the upper part to leave a seat. Chamfer the entry.
    recess=cq.Workplane('XY',origin=(0,0,start)).circle(pocket).extrude(lip+1)
    upright=upright.cut(recess).edges('>Z').chamfer(.75)
    if gauge:
        upright=upright.edges('<Z').chamfer(.35)
    for deg in angles:
        body=body.union(upright.rotate((0,0,0),(0,0,1),deg))
    solid=body.val()
    assert solid.isValid() and len(solid.Solids())==1
    return solid
if __name__=='__main__':
    for name,test in [('R2-74_Stand',False),('R2-74_Fit_Check',True)]:
        part=make(test)
        base=str(out/name)
        part.exportStl(base+'.stl',tolerance=.025,angularTolerance=.07,relative=False)
        if not test: part.exportStep(base+'.step')
        print(name,'solid volume in cubic cm',part.Volume()/1000,'height in mm',part.BoundingBox().zlen)
