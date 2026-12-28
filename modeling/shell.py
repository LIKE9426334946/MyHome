"""Walls are built between openings. Visual panels, frames and collisions use
the same cut list. The one staircase has a continuous walking surface."""
from details import *
from kit import make,hit,place
from config import *

def door(x,name,width=1.164,swing=1):
    return (x,width,0,DOOR_H,name,swing)
def window(x,w,sill=.092,head=2.795,tint='Glass'):
    return (x,w,sill,head,'',tint)

def door_panel(w,key):
    h=DOOR_H-.056
    glass=key=='terrace'
    m='Walnut' if key=='entry' else ('Carbon' if glass else 'Honey')
    if glass:
        for x in [.039,w-.039]:box((x,0,h/2+.009),(.078,.061,h),m,.005)
        for z in [.054,h-.031]:box((w/2,0,z),(w-.155,.061,.081),m,.005)
        box((w/2,0,h/2),(w-.156,.014,h-.131),'Glass')
    else:
        box((w/2,0,.009+h/2),(w,.052,h),m,.005,2,vertical=True)
        for s in [-1,1]:
            for i in range(4 if key=='entry' else 2):
                x=.122+i*.057
                box((x,s*.0265,h/2+.009),(.009,.002,h-.03),'Mocha')
            box((w-.208,.0265*s,h*.5),(.006,.002,h-.015),'Bronze')
            if key=='entry':
                for i in range(17):
                    box((.359+i*.037,.03*s,h/2+.009),(.025,.014,h-.025),'Teak',.004,vertical=True)
    for s in [-1,1]:
        with at((w-.092,0,1.016),(90,0,0)):
            cyl((0,0,s*.032),.037,.019,'Ink')
            cyl((0,0,s*.058),.016,.051,'Bronze')
            box((-.061,0,s*.087),(.164,.023,.024),'Ink',.01,3)
            cyl((0,-.115,s*.032),.023,.019,'Ink')
            cyl((0,-.115,s*.043),.012,.006,'Bronze')
    for z in [.253,1.119,2.006]:
        cyl((0,0,z),.021,.124,'Bronze',16,bevel=.004)

def glazing(w,h,tint):
    box((0,0,h/2),(w-.064,.012,h-.061),tint)
    count=max(1,round(w/1.34))
    for i in range(count+1):
        x=(i/count-.5)*(w-.056)
        box((x,0,h*.5),(.053,.117,h),'Ink',.004,1)
    for z in [.027,h-.027]:
        box((0,0,z),(w-.078,.115,.054),'Ink',.004,1)
    if h>2.37:
        box((0,0,h-.475),(w-.078,.078,.028),'Carbon',.002)
    if tint=='Shower':
        for i in range(12):
            box((0,-.064,.045+i*(h-.09)/11),(w-.09,.022,.017),'Fog',.003,1)

def wall(key,x,y,end,openings=(),z=0,north=False,outer=False,inside=-1,mat='Plaster'):
    start=y if north else x
    w=end-start
    t=OUTER if outer else INNER
    shapes=[]
    opaque=[]
    angle=90 if north else 0
    def origin(mid):
        return (x,mid) if north else (mid,y)
    def draw():
        def fill(l,r,b,h,trim=False):
            if r-l<.001 or h-b<.001:return
            bounds(l,r,-t/2,t/2,b,h,mat)
            if trim:
                for s in ([inside] if outer else [-1,1]):
                    box(((l+r)/2,s*(t/2+.008),.052),(r-l,.016,.104),'White',.003,1)
        cursor=0
        for mid,width,b,h,name,flag in sorted(openings):
            m=mid-start;l=m-width/2;r=m+width/2
            assert l>=cursor and r<=w,(key,l,r,w)
            fill(cursor,l,0,CEILING,True)
            fill(l,r,0,b)
            fill(l,r,h,CEILING)
            with at((m,0,b)):
                if name:
                    wood='Carbon' if name=='terrace' else 'Walnut'
                    for s in [-1,1]:
                        box((s*(width/2-.018),0,h/2),(.041,t+.048,h),wood,.004,vertical=True)
                        for v in [-1,1]:
                            box((s*width/2,v*(t/2+.016),h/2+.012),(.076,.028,h+.024),wood,.005,vertical=True)
                    box((0,0,h-.017),(width+.071,t+.05,.048),wood,.004)
                    box((0,0,.003),(width-.082,t+.05,.006),'Bronze',.002)
                else:
                    glazing(width,h-b,flag)
                    box((0,0,-.019),(width+.079,t+.104,.038),'Travertine',.006)
            cursor=r
        fill(cursor,w,0,CEILING,True)
    cursor=0
    for mid,width,b,h,name,flag in sorted(openings):
        m=mid-start;l=m-width/2;r=m+width/2
        if l>cursor:
            shapes.append(hit(l-cursor,t,CEILING,(l+cursor)/2))
            opaque.append(shapes[-1])
        if h < CEILING-.07:
            opaque.append(hit(width,t,CEILING-h,m,0,h))
        if b>.08:
            opaque.append(hit(width,t,b,m))
        if name:
            shapes.append(hit(width,t,CEILING-h+.043,m,0,h-.043))
            for s in [-1,1]:shapes.append(hit(.062,t+.037,h,m+s*(width/2-.01)))
            leaf=width-.091
            asset='door_'+name
            make(asset,lambda:door_panel(leaf,name),[hit(leaf,.062,DOOR_H-.052,leaf/2,0,.005)],'doors')
            place(asset,*origin(mid-leaf/2),z,angle,kind='doors',swing=flag,width=leaf,id=name)
        else:
            # The glass panel closes the entire opening to the player.
            shapes.append(hit(width,t,CEILING,m))
        cursor=r
    if cursor<w:
        shapes.append(hit(w-cursor,t,CEILING,(w+cursor)/2))
        opaque.append(shapes[-1])
    make(key,draw,shapes,'building',solids=opaque)
    place(key,x,y,z,angle,kind='building')

def stairwell():
    a=STAIRS
    x1,x2,start,end=a['left'],a['right'],a['start'],a['end']
    rise=a['rise']/a['steps'];t=a['tread']
    length=end-start
    slope=math.degrees(atan2(LEVEL-rise,length))
    w=x2-x1;cx=(x1+x2)/2
    def railing(x):
        for i in range(18):
            y=start+i*t
            z=rise*(i+1)
            cyl((x,y,z+.467),.017,.973,'Carbon',12)
            cyl((x,y,z+.031),.032,.058,'Bronze',12)
        for h in [.35,.635,.89]:
            beam((x,start,h+rise),(x,end,h+LEVEL),.012,'Carbon',8)
        beam((x,start,1+rise),(x,end,1+LEVEL),.044,'Walnut',18)
    def draw():
        for i in range(a['steps']-1):
            y=start+i*t
            z=rise*(i+1)
            bounds(x1,x2,y,y+t,0,z-.046,'Plaster')
            box((cx,y+t*.5-.014,z-.024),(w,.305,.048),'Honey',.009)
            box((cx,y-.002,z-.066),(w-.1,.006,.024),'Walnut',.002)
            if i%3==1:box((cx,y-.006,z-.066),(w-.42,.006,.01),'LED',.002)
        for x in [x1+.058,x2-.058]:
            railing(x)
        # Upper guard on the return and over the approach.
        for p,q in [((x1-.038,start),(x1-.038,end)),((x2+.023,start),(x2+.023,end)),((x1-.038,start-.05),(x2+.023,start-.05))]:
            n=math.ceil(math.dist(p,q)/.32)
            for i in range(n+1):
                x=p[0]+(q[0]-p[0])*i/n
                y=p[1]+(q[1]-p[1])*i/n
                cyl((x,y,LEVEL+.533),.014,1.066,'Carbon',10)
            for h in [.239,.73,1.078]:
                beam((*p,LEVEL+h),(*q,LEVEL+h),.034 if h>1 else .011,'Walnut' if h>1 else 'Carbon')
    # Ramp top follows the noses. Side guards extend below it for the enclosed storage.
    ramp_start = start-t
    coll=[hit(w,math.hypot(end-ramp_start,LEVEL)+.012,.1,cx,
              (ramp_start+end)/2+.05*sin(radians(slope)),
              LEVEL/2-.05*cos(radians(slope))-.05,tilt=slope)]
    for x in [x1+.039,x2-.039]:
        for i in range(a['steps']-1):
            h=(i+1)*rise+1
            coll.append(hit(.111,t,h,x,start+(i+.5)*t))
        coll.append(hit(.123,length,1.079,x,(start+end)/2,LEVEL))
    coll+=[hit(w,.084,1.086,cx,start-.046,LEVEL),hit(w,.074,LEVEL-.101,cx,end-.04)]
    make('oak_stairs',draw,coll,'building')
    place('oak_stairs',0,0,zone='stairs',kind='building')

def deck():
    x0,x1=-1.02,6.985
    y0,y1=5.4,7.627
    w=x1-x0;d=y1-y0
    def draw():
        bounds(x0,x1,y0,y1,-.239,-.049,'Plaster',.009)
        for i in range(17):
            y=y0+d/17*(i+.5)
            box(((x1+x0)/2,y,-.027),(w,d/17-.006,.054),'Teak',.004,offset=(.16*i,.23*i))
        for x in [x0+.06,x1-.06]:
            box((x,(y0+y1)/2,.558),(.024,d-.12,1.064),'Glass')
            for z in [.043,1.115]:box((x,(y0+y1)/2,z),(.074,d,.062),'Carbon',.009)
        for i in range(7):
            x=x0+.059+i*(w-.118)/6
            box((x,y1-.06,.565),(.039,.062,1.113),'Carbon',.005)
            if i<6:box((x+(w-.118)/12,y1-.06,.554),((w-.118)/6-.024,.021,1.062),'Glass')
        for z in [.043,1.115]:box(((x0+x1)/2,y1-.06,z),(w,.078,.062),'Carbon',.009)
    coll=[hit(w,d,.239,(x0+x1)/2,y0+d/2,-.239),hit(w,.095,1.165,(x0+x1)/2,y1-.06)]
    coll += [hit(.09,d,1.16,x,y0+d/2) for x in [x0+.06,x1-.06]]
    make('balcony',draw,coll,'building')
    place('balcony',0,0,LEVEL,kind='building')

def build():
    a=STAIRS
    # Keep separate ceiling, fascia and floor finishes to align UVs at the stair aperture.
    def slab(name,rects,z,roof=False):
        def draw():
            for x0,x1,y0,y1 in rects:
                bounds(x0,x1,y0,y1,-SLAB,-.024,'Ceiling')
                bounds(x0,x1,y0,y1,-.024,0,'Slate' if roof else 'Planks',offset=((x1+x0)/2,(y1+y0)/2))
        plates=[hit(x1-x0,y1-y0,SLAB,(x0+x1)/2,(y0+y1)/2,-SLAB) for x0,x1,y0,y1 in rects]
        make(name,draw,plates,'building',solids=plates)
        place(name,0,0,z,kind='building')
    slab('foundation',[(-7,7,-5.4,5.4)],0)
    slab('gallery_slab',[(-7,a['left'],-5.4,5.4),(a['right'],7,-5.4,5.4),
                         (a['left'],a['right'],-5.4,a['start']),(a['left'],a['right'],a['end'],5.4)],LEVEL)
    slab('flat_roof',[(-7.45,7.45,-5.82,5.83)],LEVEL*2,True)
    wall('front',-7,-5.3,7,[window(-4.08,4.87),door(.175,'entry',1.368,-1),window(2.776,1.608,1.16,2.73),window(5.538,1.57,1.707,2.589,'Shower')],outer=True,inside=1)
    wall('rear',-7,5.3,7,[window(-4.576,3.94),window(2.44,3.29,1.129,2.339)],outer=True)
    wall('west',-6.9,SOUTH,NORTH,[window(2.661,4.011)],north=True,outer=True)
    wall('east',6.9,SOUTH,NORTH,[window(.371,2.28,.29,2.738)],north=True,outer=True,inside=1)
    wall('wash_side',BATH_X,SOUTH,BATH_Y-.07,north=True)
    wall('wash_front',BATH_X-.07,BATH_Y,EAST,[door(5.375,'washroom',swing=-1)])
    wall('master_wall',MASTER_X,SOUTH,MASTER_Y-.07,[door(-3.038,'ensuite',swing=1),door(-.496,'bedroom')],LEVEL,True)
    wall('suite_rear',MASTER_X+.07,ENSUITE_Y,ENSUITE_X+.07,z=LEVEL)
    wall('suite_side',ENSUITE_X,SOUTH,ENSUITE_Y-.07,z=LEVEL,north=True)
    wall('library_back',WEST,MASTER_Y,MASTER_X+.07,z=LEVEL)
    wall('study_wall',MASTER_X,MASTER_Y+.07,NORTH,[door(2.591,'study',swing=-1)],LEVEL,True)
    wall('cinema_side',GAME_X,SOUTH,GAME_Y-.07,z=LEVEL,north=True)
    wall('cinema_front',GAME_X-.07,GAME_Y,EAST,[door(5.319,'cinema',swing=-1)],LEVEL)
    wall('upper_front',-7,-5.3,7,[window(-4.213,4.426),window(.354,1.604,1.61,2.613,'Shower'),window(2.863,1.457),window(5.42,2.091,.848,2.724)],LEVEL,outer=True,inside=1)
    wall('upper_rear',-7,5.3,7,[window(-4.249,4.06,.812),window(.18,1.806),door(2.249,'terrace',1.348),window(4.832,3.638)],LEVEL,outer=True)
    wall('upper_west',-6.9,SOUTH,NORTH,[window(3.243,3.111)],LEVEL,True,True)
    wall('upper_east',6.9,SOUTH,NORTH,[window(-3.32,2.588,.21,2.61),window(3.298,2.677)],LEVEL,True,True,1)
    stairwell()
    deck()
    for i,(x,y,z,w,angle) in enumerate([(-4.08,-5.013,0,4.87,0),(-6.586,2.661,0,4.02,-90),
           (-4.576,5.009,0,3.94,180),(-4.213,-5.012,LEVEL,4.42,0),
           (-6.592,3.243,LEVEL,3.11,-90),(4.832,5.03,LEVEL,3.638,180)]):
        key='linen_drape_'+str(i)
        make(key,lambda:curtain(w,2.901))
        place(key,x,y,z,angle)
    for name,x,y,w,d,z in [('wash_floor',5.393,-3.433,2.799,3.524,0),('suite_floor',.348,-3.655,2.791,3.083,LEVEL)]:
        make(name,lambda:box((0,0,.005),(w,d,.01),'Tile',.003),kind='building')
        place(name,x,y,z,kind='building')
