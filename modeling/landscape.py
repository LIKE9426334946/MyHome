"""Enclosed garden with a path, ornamental grasses and branching trees."""
from details import *
from kit import make,hit,place
from config import *

def tree(height,spread,style):
    base=height*.028
    tilt=.11*height
    trunk=[(0,0,0),(-.029*height,0,height*.19),(.015*height,.023*height,height*.358),
           (.055*height,-.017*height,height*.648),(.038*height,.008*height,height*.918)]
    for i in range(4):
        beam(trunk[i],trunk[i+1],base*(1.16-.227*i),'Bark',12,base*(.94-.224*i))
    for i in range(6):
        a=pi*i/3+.13
        beam((0,0,.38),(base*2.41*cos(a),base*2.41*sin(a),.027),base*.61,'Bark',9,.044)
    for i in range(17):
        level=i/17
        angle=i*137.53+rng.uniform(-20,20)
        z0=(.265+.535*level)*height
        start=Vector(trunk[1]).lerp(Vector(trunk[2]),(z0/height-.19)/.168) if z0<height*.358 else Vector(trunk[2]).lerp(Vector(trunk[3]),min(1,(z0/height-.358)/.29))
        start.z=z0
        with at(start,angle):
            reach=spread*(1.05-level*.597)*rng.uniform(.67,1.19)
            end=Vector((reach,.13*reach,height*rng.uniform(.108,.243)))
            mid=Vector((.47*reach,-.127*reach,end.z*.576))
            beam((0,0,0),mid,base*.416,'Bark',8,base*.231)
            beam(mid,end,base*.26,'Bark',8,.014)
            for j in range(4):
                p=end+Vector((rng.uniform(-.69,.28)*spread,rng.uniform(-.48,.52)*spread,rng.uniform(-.35,.39)*spread))
                beam(mid.lerp(end,.64),p,.022,'Bark',6,.008)
                for k in range(5):
                    leaf=p+Vector((rng.uniform(-.36,.36)*spread,rng.uniform(-.36,.36)*spread,rng.uniform(-.27,.27)*spread))
                    hue=style[rng.randrange(len(style))]
                    w=spread*rng.uniform(.602,1.117)
                    with at(leaf,(rng.uniform(-46,57),rng.uniform(-34,57),rng.uniform(0,360))):
                        grid(1,1,lambda u,v:((u-.5)*w,.16*w*sin(v*pi),(v-.48)*w),'Crown'+str(hue))

def yard():
    box((0,0,-.226),(134,134,.238),'Grass')
    for i in range(10):
        box((.167,-6.38-i*.764,-.087),(1.546,.702,.094),'Paver',.017)
    bounds(-1.46,1.848,-6.808,-5.398,-.141,-.019,'Travertine',.012)
    for x in [-1.41,1.791]:
        for y in [-6.682,-8.387,-10.79]:
            cyl((x,y,.204),.067,.601,'Carbon',18,bevel=.011)
            cyl((x,y,.407),.071,.093,'Halo',18)
    for a in [0,90,180,270]:
        with at(rot=a):
            box((0,14.203,.697),(28.48,.236,1.614),'Plaster',.014)
            box((0,14.203,1.531),(28.613,.296,.095),'Slate',.01)
            for j in range(8):
                box((-12.439+j*3.548,14.204,.851),(.223,.311,1.956),'Travertine',.014)
            for i in range(13):
                if a==180 and i==6:continue
                pebble((-12.127+i*2.02,13.241,.211),(1.28,.81,rng.uniform(.64,1.18)),'Hedge',16,8,.523,.127)
    # A low ridge keeps the distant horizon above the garden fence.
    for i in range(17):
        with at(rot=i*(360/17)):
            pebble((0,47,-1.32),(rng.uniform(11,25),rng.uniform(10,22),rng.uniform(4,13)),'Hedge',32,16,.91,.04)

def grasses():
    for i in range(44):
        x=rng.uniform(-1.93,1.93);y=rng.uniform(-.426,.426)
        h=rng.uniform(.14,.49)
        for j in range(18):
            a=rng.uniform(0,pi*2)
            l=h*rng.uniform(.61,1.262)
            def blade(u,v):
                t=(u-.5)*.029*(1.06-v)
                r=l*v**2*.82
                return (x+r*cos(a)-sin(a)*t,y+r*sin(a)+cos(a)*t,l*v-.057*v*v)
            grid(1,3,blade,'Blade' if j%2 else 'Leaf3')
        if i%4==1:
            beam((x,y,0),(x+.06,y,h*1.34),.004,'Stem',5)
            for k in range(5):
                a=k*2*pi/5
                pebble((x+.06+.023*cos(a),y+.023*sin(a),h*1.34),(.021,.021,.013),'Lemon' if i%3==1 else 'Ivory',7,4)

def facade():
    # Thin fascia bands, a cantilevered porch and a cedar screen.
    for z in [3.092,6.36]:
        w,d=(14.327,11.126) if z<4 else (14.956,11.753)
        for s in [-1,1]:
            box((0,s*d/2,z),(w,.103,.194),'Carbon',.008)
            box((s*w/2,0,z),(.103,d,.194),'Carbon',.008)
    box((.181,-6.2,2.814),(3.324,1.774,.169),'Carbon',.012)
    box((.181,-6.218,2.731),(3.253,1.687,.028),'Teak')
    for x in [-1.249,1.596]:
        box((x,-6.912,1.319),(.127,.126,2.842),'Carbon',.007)
    for x in [-.824,1.171]:
        with at((x,-5.49,1.72)):
            cyl((0,0,0),.076,.382,'Carbon',16)
            for h in [-.151,.151]:cyl((0,0,h),.079,.052,'Halo',16)
    for x in [-1.93,1.586,4.243,6.823]:
        for i in range(6):
            box((x-.154+i*.061,-5.436,3.09),(.037,.073,6.198),'Teak',.004,1,vertical=True)
    for s in [-1,1]:
        box((s*6.954,-5.461,3.166),(.187,.233,6.438),'Travertine',.008)
    for s in [-1,1]:
        box((s*6.954,5.428,3.156),(.187,.198,6.438),'Travertine',.008)
    for x in [-.831,6.773]:
        box((x,7.419,1.436),(.178,.183,3.083),'Carbon',.009)

def build():
    make('grounds',yard,[hit(100,100,.18,0,0,-.288),hit(3.308,1.432,.132,.174,-6.104,-.152)]+
         [hit(28.6,.355,1.733,0,s*14.186,-.093) for s in [-1,1]]+
         [hit(.355,28.6,1.733,s*14.186,0,-.093) for s in [-1,1]],'garden')
    place('grounds',0,0,kind='garden')
    make('canopy',facade,[hit(.158,.158,2.839,x,-6.913,-.107) for x in [-1.249,1.596]]+
         [hit(.19,.19,3.074,x,7.419,-.107) for x in [-.831,6.773]],'building')
    place('canopy',0,0,kind='building')
    make('wildflowers',grasses,kind='garden')
    for x,y,a in [(-4.389,-6.419,0),(4.258,-6.522,0),(-8.169,2.33,90),(-4.213,6.553,0),
                  (2.46,8.202,0),(8.331,-1.53,90),(8.439,3.782,90),(-8.307,-3.668,90)]:
        place('wildflowers',x,y,-.119,a,kind='garden')
    types=[(6.61,1.59,[0,1,2,3]),(8.517,1.702,[0,3,4,0,3]),(5.136,1.261,[1,2,3])]
    for i,(h,r,s) in enumerate(types):
        make('tree_'+str(i),lambda:tree(h,r,s),[hit(.421,.421,3.471)],'garden')
    for i,(x,y) in enumerate([(-10.374,-6.261),(-11.596,1.299),(-10.597,6.719),(-5.487,9.886),(-.594,11.34),
             (6.428,10.845),(10.893,4.733),(11.331,-3.239),(8.107,-9.873),(3.728,-10.315),(-5.118,-10.442),(-10.656,-11.214)]):
        place('tree_'+str(i%3),x,y,-.106,i*78,kind='garden')
    rand=random.Random(765)
    for i in range(26):
        a=i*pi/13;r=rand.uniform(18,27)
        place('tree_'+str(i%3),r*cos(a),r*sin(a),-.116,i*13,kind='garden')
