"""Tube-style desk enclosure, rev B. Python + CadQuery 2.7, dimensions in mm.
Parts export in print orientation. For either size print two identical rings.
Keep a clean copy. Regeneration replaces STLs and the STEP assemblies.
"""
import cadquery as cq
from pathlib import Path
from math import hypot, sqrt
OUT=Path(__file__).resolve().parent
L=186.0     # distance between inside faces of rings
join=10.0   # body/cover seam, measured from back
rim=7.5     # visible end band thickness
catch=9.0   # depth of locating tabs
play=.40   # clearance on each flat
# internal width, depth, wall, outer curvature limit, ring diameter
options={'Slim':(61.4,31.4,2.1,35.75,72.8),
         'Roomy':(78,48,2.5,48.7,100)}
def block(w,h,d,x=0,y=0,z=0,r=0):
    q=cq.Workplane('XY',origin=(x,y,z)).box(w,h,d,centered=(1,1,0))
    return q.edges('|Z').fillet(r) if r else q
def disc(r,h,z=0):
    return cq.Workplane('XY',origin=(0,0,z)).circle(r).extrude(h)
def parts(size):
    w,d,t,limit,od=options[size]
    W=w+2*t
    D=d+2*t
    R=od/2
    assert limit >= hypot(w/2,d/2)+1 and R>limit+.35
    # Split the hollow, rounded rectangle along its side walls. The underside
    # of each panel lies on the bed. The USB end always points toward +Y.
    shell=block(W,L,D).intersect(cq.Workplane('XZ',origin=(0,L/2+1,D/2)).circle(limit).extrude(L+2))
    shell=shell.cut(block(w,L+2,d,z=t))
    back=shell.intersect(block(W+2,L+2,join))
    face=shell.intersect(block(W+2,L+2,D,z=join))
    # Drop-in notches in the removable front half, open toward the back.
    for sign in [-1,1]:
        face=face.cut(block(12,54,D/2+3,sign*W/2,101-L/2,join-1))
    face=face.cut(block(12,47,D/2+4,W/2,41-L/2,join-1))
    face=face.cut(block(w-11,42,t+4,0,48-L/2,D-t-1,4))
    for k in range(6):
        face=face.cut(block(w*.53,3.2,t+3,0,119+7*k-L/2,D-t-1,1.5))
    # Cable tie points on the larger back. For the slim case retain the
    # assembly with very thin removable pads and leave the edge space free.
    if size=='Roomy':
        for sign in [-1,1]:
            for pos in (25,58,121,156):
                back=back.cut(block(3.5,10,t+3,sign*34,pos-L/2,-1,1.6))
    fb=face.rotate((0,0,0),(0,1,0),180).translate((0,0,D))
    # Circular end stop. The four separated locators keep the corners open
    # and the outer band continuous. Central openings pass the USB cable.
    ring=disc(R,rim).edges('>Z').chamfer(.55).edges('<Z').chamfer(.65)
    ring=ring.cut(block(w-10,d-6,rim+2,z=-1,r=3))
    ax,ay=W/2+play,D/2+play
    for sign in [-1,1]:
        a=block(R,15,catch+1,sign*(ax+R/2),0,rim-1)
        b=block(35,R,catch+1,0,sign*(ay+R/2),rim-1)
        for tab in [a,b]:
            q=tab.intersect(disc(R-.65,catch+1,rim-1)).edges('>Z').chamfer(.55)
            ring=ring.union(q)
    # Companion gauge. Its open cross section reproduces the free rectangle.
    fit=block(W,12,d+t).cut(block(w,15,d+1,z=t))
    return {'Back':back.val(),'Cover':fb.val(),'Ring':ring.val(),'Fit':fit.val()}
def positioned(name,solid,size):
    w,d,t,_,_=options[size]
    half=d/2+t
    if name=='Ring':return solid
    if name=='Top':return solid.rotate((0,0,0),(1,0,0),180).translate((0,0,L+2*rim))
    if name=='Cover':
        solid=solid.rotate((0,0,0),(0,1,0),180).translate((0,0,2*half))
    return solid.translate((0,0,-half)).rotate((0,0,0),(1,0,0),90).translate((0,0,L/2+rim))
if __name__=='__main__':
    for size in options:
        folder=OUT/size
        folder.mkdir(exist_ok=True)
        models=parts(size)
        a=cq.Assembly(name='Desk_'+size)
        for name,p in models.items():
            assert p.isValid() and len(p.Solids())==1,(size,name)
            print(size,name,round(p.Volume()/1000,2))
            p.exportStl(str(folder/(name+'.stl')),tolerance=.022,angularTolerance=.07,relative=False)
        for name in ('Ring','Back','Cover','Top'):
            p=models['Ring' if name=='Top' else name]
            a.add(positioned(name,p,size),name=name,color=cq.Color('#172335' if name in ['Ring','Top'] else '#435267'))
        a.export(str(folder/(size+'.step')))
