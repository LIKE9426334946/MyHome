"""Private floor with a master suite, cinema, reading nook and terrace."""
from common import *
from kit import make,place,hit,button,lamp,mounted
from study import workstation
from config import LEVEL
from ground import tv,bathroom

def bed():
    box((0,0,.133),(1.846,2.05,.251),'Mocha',.044)
    box((0,0,.284),(2.196,2.336,.134),'Walnut',.047,4)
    box((0,1.108,.781),(2.481,.163,1.402),'Teak',.041,4,vertical=True)
    for i in range(6):
        x=(i-2.5)*.381
        cushion((x,.986,.962),(.196,.094,.473),'Canvas',edge=None,factor=.321)
    box((0,-.073,.491),(2.01,2.031,.307),'Cloud',.127,5)
    for i in [-1,1]:
        cushion((i*.486,.626,.819),(.462,.334,.142),'Ivory',(19,-3,i*3),'Oat',.45)
        cushion((i*.473,.489,.843),(.384,.257,.123),'Linen',(39,4*i,-i*5),'White',.49)
        cushion((i*.259,.282,.841),(.245,.232,.128),'Moss' if i==1 else 'Copper',(62,0,7*i),'Oat',.537)
    def duvet(u,v):
        # The top surface, overhang and hem share a single curved parameterization.
        xx=(u-.5)*2
        s=max(0,(abs(xx)-.82)/.18)
        t=max(0,(v-.796)/.204)
        x=math.copysign(1.044*(min(1,abs(xx)/.82))+.057*sin(s*pi*.57),xx)
        y=.226-1.349*min(v/.796,1)-.064*sin(t*pi*.68)
        fold=.008*cos(8*x+6*y)+.007*sin(21*x+4*y)+.005*sin(17*y+sin(10*x))+.003*cos(42*x+23*y)
        z=.747+fold-.296*max(s,t)-.095*min(s,t)
        return (x+s*.021*sin(y*24),y+t*.017*cos(x*24),z)
    grid(98,81,duvet,'Ivory',(2.6,1.923),True)
    for v in [0,.049,.991]:
        tube([duvet(i/98,v) for i in range(99)],.011 if v==0 else .005,'Oat',7)
    cushion((0,.156,.739),(1.036,.212,.074),'Ivory',edge='Linen',factor=.284)
    def blanket(u,v):
        x,y,z=duvet(u,.493+v*.284+.019*sin(u*9))
        return (x*1.024,y,z+.035+.003*sin(u*54)+.004*cos(13*v))
    grid(112,29,blanket,'Forest',(2.41,.46),True)
    for a in [.021,.046,.942,.981]:
        tube([blanket(i/112,a) for i in range(113)],.0036,'Oat',5)
    for x in [0,1]:
        for i in range(29):
            p=Vector(blanket(x,i/29))
            beam(p,p+Vector((.004,.01,-.082)),.004,'Forest',6)

def wardrobe():
    w,d=3.691,.681
    box((0,.022,1.362),(w,d-.043,2.724),'Walnut',.013)
    for i in range(6):
        x=(i-2.5)*w/6
        box((x,-d/2,1.156),(w/6-.008,.041,2.164),'Honey' if i not in [2,3] else 'Sage',.006,vertical=True,offset=(i*.256,i*.733))
        box((x,-d/2,2.47),(w/6-.008,.041,.444),'Honey',.006,vertical=True)
        a=x+.245*(1-2*(i%2))
        box((a,-.394,1.168),(.017,.029,.689),'Bronze',.007)
        for h in [.86,1.474]:
            box((a,-.374,h),(.018,.034,.017),'Bronze',.003)

def controller():
    pebble((0,0,.031),(.121,.061,.031),'White',28,12,.69)
    for x in [-1,1]:
        with at((.093*x,-.039,.03),(0,0,18*x)):
            pebble((0,0,0),(.033,.077,.034),'White',20,9,.79)
        cyl((.039*x,-.012,.066),.017,.02,'Carbon',16)
    for k in range(4):
        a=pi*k/2
        cyl((.078+cos(a)*.015,.015+sin(a)*.015,.059),.006,.012,['Jade','Wine','Brass','Peacock'][k],10)
    for w,d in [(.043,.012),(.012,.043)]:box((-.076,.013,.061),(w,d,.009),'Carbon',.003)
    box((0,.024,.063),(.057,.026,.006),'Carbon',.002)

def cinema():
    box((0,-.041,1.495),(2.753,.079,2.981),'Midnight',.016)
    for i in range(28):
        box((-.099*13.5+i*.099,-.096,1.497),(.032,.057,2.96),'Carbon',.008)
    box((0,-.137,1.526),(2.352,.024,1.374),'Violet',.011)
    with at((0,-.338,0)):
        cabinet(2.628,.426,.513,1,'SteelDoor','Slate')
        for s in [-1,1]:
            with at((s*1.066,0,.514)):
                box((0,0,.192),(.227,.215,.383),'Black',.012)
                for z in [.115,.285]:
                    beam((0,-.105,z),(0,-.117,z),.069,'Ink',24)
                    with at((0,-.118,z),(90,0,0)):
                        hoop((0,0,0),.056,.003,'Nickel')
                        cyl((0,0,0),.026,.012,'Carbon')
        box((0,-.224,.077),(2.58,.01,.021),'Ice',.004)

def bean():
    def ring(u,v):
        a=2*pi*u
        p=sin(v*pi)**.516
        r=.569*p*(1+.019*sin(16*a+5*v)+.026*sin(6*a+3*v))
        return (r*cos(a),.592*p*sin(a)+.211*v,
                .02+.649*v+max(0,sin(a))**2*p*.263*v-.181*v**3+.022*sin(7*a)*p)
    grid(64,32,ring,'Ocean',(3.716,1.482))
    cushion((0,-.104,.494),(.413,.333,.083),'Ocean',(-9,0,0),'Midnight',.752)
    cushion((0,.358,.686),(.436,.193,.297),'Ocean',(-26,0,0),None,.711)
    cushion((-.152,.094,.694),(.214,.204,.12),'Copper',(63,5,9),'Oat',.515)
    for u in [.037,.431,.653,.874]:tube([ring(u,i/21) for i in range(1,21)],.006,'Midnight',6)

def wicker():
    for x in [-.253,.253]:
        for y in [-.214,.214]:
            beam((x*1.18,y*1.29,.018),(x,y,.398),.022,'Walnut',12,.039)
    cyl((0,0,.403),.366,.087,'Teak',36,bevel=.017)
    cushion((0,-.022,.479),(.344,.34,.081),'Linen',edge='Oat',factor=.718)
    def rail(t,v):
        a=t*3.86-.362
        r=.342+.075*v
        return (cos(a)*r,sin(a)*r,.417+v*(.301+.174*sin(a)))
    for k in range(41):beam(rail(k/40,0),rail(k/40,1),.008,'Honey',7)
    for t in [.34,.433,.529,.612,.717,.811,1]:
        tube([rail(k/40,t) for k in range(41)],.024 if t==1 else .008,'Walnut' if t==1 else 'Teak',8)
    cushion((0,.219,.684),(.268,.108,.201),'Moss',(-21,0,0),None,.645)

def side_table():
    cyl((0,0,.024),.227,.048,'Carbon',36,bevel=.011)
    cyl((0,0,.248),.027,.406,'Bronze')
    cyl((0,0,.489),.354,.076,'Honey',40,bevel=.029)
    with at((.085,.061,.53)):mug(m='Jade')
    with at((-.107,-.073,.53),27):stack(1,.205)

def main_suite():
    z=LEVEL
    make('platform_bed',bed,[hit(2.213,2.35,.733),hit(2.476,.304,1.491,0,1),hit(1.917,.69,.329,0,.626,.73)])
    make('night_table',lambda:cabinet(.596,.49,.539,2,'Teak','Travertine'),[hit(.618,.536,.539)])
    make('bedside_lamp',bedside_lamp,[hit(.261,.268,.42)])
    make('wardrobe',wardrobe,[hit(3.698,.719,2.742)])
    place('platform_bed',-5.534,-2.154,z,90)
    place('wardrobe',-4.524,.721,z)
    place('woven_rug',-4.144,-2.164,z)
    for y in [-3.793,-.512]:
        table=place('night_table',-6.444,y,z,90)
        mounted(table,'bedside_lamp',0,.026,.54,0,'bedroom')
        lamp('bedroom',-6.312,y,z+.879,.448,1.971,'ffc98d')
    place('poster_1',-6.795,-2.716,z+2.116,90)
    place('poster_0',-6.795,-1.586,z+2.116,90)
    place('dracaena',-1.859,-4.418,z)
    button('bedroom',-1.194,.357,z+1.278,-90)
    lamp('bedroom',-3.531,-2.279,z+2.627,1.006,4.199,'ffdfb7',True)
    for y in [-.079,-3.951]:
        for x in [-5.712,-2.646]:place('downlight',x,y,z+3,0,'bedroom')
    bathroom(True)

def games():
    z=LEVEL
    make('cinema_wall',cinema,[hit(2.76,.257,2.97,0,-.137),hit(2.639,.523,.572,0,-.319)])
    make('beanbag',bean,[hit(.974,1.02,.629,0,.083),hit(.758,.388,.355,0,.381,.629)])
    make('cinema_screen',lambda:tv(2.259,'Orbit'),[hit(2.298,.095,1.317,0,-.006,-.658)])
    make('controller',controller)
    wall=place('cinema_wall',3.997,-1.356,z,90,'cinema')
    mounted(wall,'cinema_screen',0,-.194,1.526)
    for s in [-1,1]:
        mounted(wall,'controller',s*.284,-.338,.515,s*18)
    workstation(5.391,-4.715,z,180,True)
    place('gaming_chair',5.442,-3.531,z,-23)
    place('beanbag',6.142,-1.117,z,108)
    place('indigo_rug',5.536,-1.421,z,90)
    place('poster_1',6.796,.409,z+1.563,-90)
    button('cinema',6.123,1.584,z+1.281)
    lamp('cinema',5.507,-2.717,z+2.589,.943,3.727,'b9ccff',True)
    lamp('cinema',4.505,-1.249,z+2.222,.67,2.366,'9473ff')
    lamp('cinema',5.363,-4.525,z+1.536,.574,2.537,'4de0ed')
    for y in [-3.9,-.374]:place('downlight',5.324,y,z+3,0,'cinema')

def landing():
    z=LEVEL
    make('wicker',wicker,[hit(.717,.704,.669),hit(.704,.268,.22,0,.274,.665)])
    make('side_table',side_table,[hit(.626,.626,.582)])
    place('wicker',5.818,3.962,z,-38)
    place('side_table',4.624,4.156,z)
    place('lamp',6.187,2.966,z,0,'hall')
    place('olive',-.462,4.461,z)
    place('poster_2',-.499,-1.965,z+1.636,180)
    place('poster_1',.709,-1.965,z+1.636,180)
    place('olive',1.297,-1.354,z)
    for x,y in [(.413,3.443),(3.525,3.357),(.493,-.19),(5.893,3.616)]:
        place('downlight',x,y,z+3,0,'hall')
    lamp('hall',1.602,3.196,z+2.601,1.147,4.761,'ffdaac',True)
    lamp('hall',.175,-.289,z+2.489,.779,3.613,'ffe1be')
    lamp('hall',6.182,2.961,z+1.56,.512,2.752,'ffbd78')
    button('hall',4.384,1.735,z+1.24,180)
    for y in [-2.561,-1.046,.469]:
        place('globe',2.864,y,z,0,'stairs')
        lamp('stairs',2.812,y,z+1.974,.793,4.729,'ffd399',False,56)
    button('stairs',3.844,-3.911,1.277,-90)
    button('stairs',.089,-1.964,z+1.194,180)
    for x,y,m in [(-.464,6.061,'rubber_tree'),(.452,6.912,'olive'),(6.375,6.036,'dracaena')]:
        place(m,x,y,z)
    place('side_table',4.326,6.502,z)
    place('wicker',3.287,6.464,z,109)
    place('wicker',5.438,6.438,z,-108)

def build():
    main_suite()
    games()
    landing()
