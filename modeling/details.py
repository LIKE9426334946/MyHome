"""Shared interior details. Local furniture front faces south (–Y)."""
from geometry import *

def pot(r,h,m="Glaze"):
    lathe((0,0,0),[(r*.74,0),(r*.83,.026*h),(r*.99,h*.92),(r,h*.98),
                   (r*.98,h),(r*.9,h),(r*.88,h*.83)],m,36)
    cyl((0,0,h*.913),r*.91,.012,'Soil',32)
    hoop((0,0,h*.84),r*.974,h*.012,'Bronze')

def plant(h=1.72,r=.22,m="Glaze",count=28,slim=1.0):
    base=h*.245
    pot(r,base,m)
    for i in range(count):
        a=2*pi*i*1.618+rng.random()*.36
        layer=i/count
        spread=h*rng.uniform(.13,.26)*(1.26-layer*.76)*slim
        z=h*(.31+.51*layer+rng.uniform(-.03,.045))
        length=h*rng.uniform(.128,.22)
        width=length*rng.uniform(.18,.32)
        with at((0,0,0),math.degrees(a)):
            p=(r*rng.uniform(0,.53),0,base*.90)
            end=(spread*.55,0,z)
            tube([p,(spread*.34,0,z*.59+base*.41),end],.004*h,'Stem',6)
            def leaf(u,v):
                t=(u-.5)*2
                w=sin(v*pi)**.75
                return (spread*.55+length*v*(1.13-layer*.71)*slim,
                        t*width*w+.12*width*sin(v*5),
                        z+length*((.88*layer-.34)*v+.42*sin(v*2.74)+.13*t*t*w+.026*sin(v*18)*t))
            grid(5,9,leaf,'Leaf'+str(rng.choice([0,1,2,3,4,4,5] if layer>.42 else [0,1,1,2,4])))
            if h>.8:tube([leaf(.5,k/9) for k in range(9)],.0018*h,'Leaf3',5)

def bouquet(h=.56,glaze='Glaze'):
    lathe((0,0,0),[(.12*h,0),(.18*h,.03*h),(.21*h,.23*h),(.2*h,.29*h),
                   (.086*h,.40*h),(.082*h,.48*h),(.065*h,.49*h),(.06*h,.426*h)],glaze,36)
    for i in range(11):
        with at(rot=i*137.5):
            l=h*rng.uniform(.76,1.13)
            end=(rng.uniform(.08,.35)*h,0,l)
            tube([(0,0,h*.39),(.02*h,0,.53*h),end],.004*h,'Stem',6)
            for j in range(3):
                with at((end[0]*(.42+j*.18),0,h*.54+(l-h*.54)*(.34+j*.22)),(15,-35,55*(-1)**j)):
                    pebble((h*.064,0,0),(h*.103,h*.038,h*.01),'Leaf'+str(i%5),10,5)
            if i%3:
                for j in range(5):
                    with at(end,72*j):
                        pebble((.028*h,0,0),(.035*h,.023*h,.029*h),'Ivory' if i%2 else 'Lemon',9,5)
                pebble(end,h*.028,'Clay',8,6)

def vase(r=.10,h=.29,m='Glaze'):
    lathe((0,0,0),[(r*.6,0),(r*.92,h*.05),(r,h*.36),(r*.94,h*.55),(r*.46,h*.76),
                   (r*.41,h*.87),(r*.43,h),(r*.32,h),(r*.28,.67*h)],m,30)
    hoop((0,0,.96*h),r*.434,.004,'Bronze')

def mug(r=.045,h=.099,m='Glaze'):
    lathe((0,0,0),[(r*.81,0),(r*.97,.11*h),(r,h),(r*.91,h),(r*.89,h*.2)],m,24)
    cyl((0,0,h*.84),r*.90,.006,'Coffee')
    with at((r,0,h*.52),(90,0,0)):hoop((0,0,0),r*.69,.006,m,22)

def stack(n=3,width=.31):
    z=0
    for i in range(n):
        with at((0,0,z),rng.uniform(-6,6)):
            w=width*(1-i*.047);d=w*.71;h=rng.uniform(.024,.044)
            color="Book"+str(rng.randrange(12))
            box((0,0,h/2),(w-.006,d-.008,h-.005),'Paper')
            for k in [.0015,h-.0015]:box((0,0,k),(w,d,.003),color)
            box((0,-d/2,h/2),(w,.009,h),color,.003,1)
            for x in [-.394*w,.32*w]:
                box((x,-d/2-.0047,h/2),(.007,.001,h*.91),'Brass')
            box((-.049*w,-d/2-.0047,h/2),(w*.42,.001,.004),'Paper')
            z+=h

def books(x0,x1,depth=.25,maxh=.31):
    x=x0
    while x1-x>.026:
        w=min(rng.uniform(.021,.065),x1-x-.002)
        h=maxh*rng.uniform(.64,1.)
        d=depth*rng.uniform(.78,1.02)
        c="Book"+str(rng.randrange(12))
        with at((x+w/2,rng.uniform(-.009,.012),0)):
            box((0,0,h*.5),(w,d,h),c)
            box((0,-d/2-.001,.5*h),(w*.958,.004,h*.994),c,.0019,1)
            box((0,0,h+.0004),(w-.006,d-.013,.001),'Paper')
            for z in [.093*h,.876*h]:
                box((0,-d/2-.0034,z),(w*.91,.001,.0035),'Bronze' if h>.236 else 'Paper')
            for j in range(rng.randrange(2,6)):
                box((0,-d/2-.0034,h*.68-.011*j),(w*rng.uniform(.35,.75),.001,.004),'Paper')
        x+=w+.002

def art(w=1.12,h=1.42,tex='Print',frame='Walnut'):
    box((0,-.022,0),(w,.044,h),frame,.009)
    box((0,-.045,0),(w-.041,.007,h-.041),'Paper')
    picture((0,-.049,0),w-.057,h-.057,tex)

def rug(w,d,tex='Rug'):
    box((0,0,.008),(w,d,.016),'Canvas',.007)
    grid(1,1,lambda u,v:((u-.5)*(w-.014),(v-.5)*(d-.014),.0162),tex)
    for s in [-1,1]:
        for i in range(59):
            x=(i-29)*w/60
            beam((x,d*s/2,.006),(x+.004,s*(d/2+rng.uniform(.032,.06)),.003),.004,'Linen',5)

def cushion(c,rad,m='Linen',rot=(0,0,0),edge='Ivory',factor=.53):
    with at(c,rot):
        pebble((0,0,0),rad,m,48,22,factor,.032)
        if edge:
            pts=[]
            for i in range(64):
                a=2*pi*i/64
                p=1+.032*(.5*sin(7*a)+.25*sin(13*a)+.25*sin(18*a))
                pts.append((power(cos(a),factor)*rad[0]*p,power(sin(a),factor)*rad[1]*p,0))
            tube(pts,.0035,edge,6,True)

def shade(z,r=.19,h=.24,m='Halo'):
    lathe((0,0,z),[(r-.008,0),(r,.005),(r*.77,h),(r*.74,h),(r-.009,.009)],m,40,cap=False)
    for zz,rr in [(z,r),(z+h,r*.77)]:hoop((0,0,zz),rr,.004,'Bronze')
    pebble((0,0,z+h*.44),r*.32,'Bulb',16,10)

def bedside_lamp():
    lathe((0,0,0),[(.09,0),(.106,.012),(.107,.073),(.084,.119),(.042,.175),(.037,.185)],'Travertine')
    cyl((0,0,.20),.015,.138,'Bronze')
    shade(.242,.163,.175)

def switch():
    box((0,-.007,0),(.112,.016,.125),'Bronze',.007,3)
    box((0,-.016,0),(.086,.012,.094),'Fog',.004,2)
    with at((0,-.022,0),(5,0,0)):
        box((0,0,0),(.079,.011,.086),'Snow',.004)
        box((0,-.0058,.026),(.021,.001,.003),'LED')

def floor_lamp():
    cyl((0,0,.025),.185,.05,'Slate',40,bevel=.01)
    cyl((0,0,.85),.015,1.64,'Bronze',18)
    cyl((0,0,.205),.024,.32,'Walnut',20)
    shade(1.42,.255,.325)
    beam((0,0,1.54),(.126,0,1.32),.002,'Brass',5)
    pebble((.126,0,1.32),.011,'Brass',10,6)

def pendant(z,r,top=3.0):
    cyl((0,0,top-.016),.084,.032,'Carbon',24,bevel=.008)
    beam((0,0,top-.022),(0,0,z+.02),.0055,'Carbon',8)
    cyl((0,0,z+.76*r),r*.126,r*.51,'Bronze')
    lathe((0,0,z),[(r,0),(r*.985,.09*r),(.79*r,.36*r),(.54*r,.585*r),(.24*r,.73*r),(.08*r,.75*r)],'Forest',48)
    cyl((0,0,z-.005),r*.97,.009,'Halo',48)
    hoop((0,0,z),r,.008,'Brass')
    pebble((0,0,z),(.24*r,.24*r,.23*r),'Bulb',20,10)

def curtain(w,h):
    beam((-w/2-.13,.13,h),(w/2+.13,.13,h),.018,'Bronze',16)
    for s in [-1,1]:
        for k in range(11):
            with at((s*(w/2+.085-k*.068),.13,h),(0,90,0)):hoop((0,0,0),.033,.004,'Brass',16)
        def drape(u,v):
            fold=.046*cos(2*pi*(8*u+.12*sin(u*13+v*3)))+.008*cos(u*107)
            spread=.789+.147*(1-v)+.03*sin(v*6)
            return (s*(w/2+.153-u*spread),.135+fold,.022+(h-.055)*v+.01*cos(10*pi*u)*(1-v))
        grid(96,20,drape,'Linen',(1.2,h),s>0)
        tube([drape(i/96,.034) for i in range(97)],.005,'Oat',6)
