"""Desk display cage A / Python + CadQuery 2.7. All dimensions in mm.
Build only the add-on. The gimbal and electronics stay independent.
Run in a copy of the original folder to overwrite the cage outputs.
"""
from pathlib import Path
import cadquery as cq
root=Path(__file__).resolve().parents[1]
for j in ('Print','CAD','Test'): (root/j).mkdir(exist_ok=True)
angles=(45,135,225,315)
pitch=72.0                 # centre to post
gap=.30                    # clearance per flat at post sockets
height=155.0               # table to underside of top deck
thick=5.5
ring_gap=.70
rings={'Slim':36.4,'Roomy':50.0}
def block(w,d,h,x=0,y=0,z=0,r=0):
    a=cq.Workplane('XY',origin=(x,y,z)).box(w,d,h,centered=(True,True,False))
    return a.edges('|Z').fillet(r) if r else a
def ring(ro,ri,h,z=0):
    return cq.Workplane('XY',origin=(0,0,z)).circle(ro).circle(ri).extrude(h)
def turn(q,a):
    return q.rotate((0,0,0),(0,0,1),a)
def tower(h):
    return block(21.5,19,h,pitch,0,0,3).edges('>Z').chamfer(1.1)
def socket(z,h):
    return block(14+2*gap,10+2*gap,h,pitch,0,z,.55)
def base():
    a=ring(93,57.85,5.5).edges('>Z').chamfer(1).edges('<Z').chamfer(.45)
    for angle in angles:
        a=a.union(turn(tower(23),angle)).cut(turn(socket(4,22),angle))
    for angle in (0,90,180,270):
        a=a.cut(turn(block(9,26,9,75,0,-1,4.3),angle))
    return a
def deck(radius):
    a=cq.Workplane('XY').circle(86).extrude(thick).edges('>Z').chamfer(.9).edges('<Z').chamfer(.45)
    for angle in angles:
        a=a.union(turn(tower(16),angle)).cut(turn(socket(-1,20),angle))
    # End ring is captured radially. Leave room for the bottom locator tabs.
    a=a.union(ring(radius+ring_gap+3.4,radius+ring_gap,10.5,thick-.5).edges('>Z').chamfer(.75))
    for angle in [0,180]:
        # Thread a strap up one side and down the other. Route leads separately.
        a=a.cut(turn(block(5,18,10,radius+8,0,-1,2),angle))
        a=a.cut(turn(block(12,30,10,74,0,-1,5.9),angle))
    for angle in [90,270]:
        a=a.cut(turn(block(14,42,9,70,0,-1,6.8),angle))
    return a
def upright(short=False):
    # Flat stock, extruded through thickness. Lower tongue is longer.
    length=height-23 if not short else 13
    v=[(-5,-18.5),(5,-18.5),(5,0),(9,0),(9,length),(5,length),
       (5,length+15),(-5,length+15),(-5,length),(-9,length),(-9,0),(-5,0)]
    a=cq.Workplane('XY').polyline(v).close().extrude(14)
    a=a.faces('>Z').edges().chamfer(.65).faces('<Z').edges().chamfer(.65)
    return a.translate((0,18.5,0))
def place_post(p,angle):
    q=p.rotate((0,0,0),(1,0,0),90).rotate((0,0,0),(0,0,1),90)
    return turn(q.translate((pitch-7,0,4.5)),angle)
def store(q,name,sub='Print'):
    p=q.val()
    assert p.isValid() and len(p.Solids())==1,name
    p.exportStl(str(root/sub/(name+'.stl')), tolerance=.024,angularTolerance=.075,relative=False)
    print(name,round(p.Volume()/1000,1))
    return p
if __name__=='__main__':
    b=store(base(),'Base')
    p=store(upright(),'Post')
    store(upright(True),'SamplePost','Test')
    store(tower(14).cut(socket(-1,16)).translate((-pitch,0,0)),'SampleSocket','Test')
    for size,radius in rings.items():
        d=store(deck(radius),'Deck_'+size)
        a=cq.Assembly(name='Cage_'+size)
        for key,s,colour in [('Base',b,'#146761'),('Deck',d.translate((0,0,height)),'#146761')]+[('Post'+str(t),place_post(p,t),'#344658') for t in angles]:
            a.add(s,name=key,color=cq.Color(colour))
        a.export(str(root/'CAD'/(size+'_Cage.step')))
