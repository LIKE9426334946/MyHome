"""Ground floor. Living furniture, foyer, dining and guest bathroom."""
from common import *
from kit import make,place,hit,lamp,button,mounted
import kitchen

def sofa():
    for x in [-1.521,0,1.535]:
        for y in [-.369,.338]:
            cyl((x,y,.066),.045,.132,'Mocha',16,.059,.007)
    for x in [.741,1.492]:cyl((x,-1.276,.066),.045,.132,'Mocha',16,.057)
    box((0,0,.209),(3.418,1.039,.223),'Sofa',.096,4)
    box((1.064,-.928,.209),(1.283,1.065,.223),'Sofa',.098,4)
    box((0,.401,.563),(3.403,.246,.748),'Sofa',.113,4)
    for x in [-1.581,1.581]:
        cushion((x,-.069,.471),(.143,.513,.232),'Sofa',edge='Piping',factor=.304)
    for i,x in enumerate([-.978,-.011,.962]):
        with at((x,0,0)):
            cushion((0,-.087 if i<2 else -.557,.394),(.483,.461 if i<2 else .927,.117),'Linen',edge='Oat',factor=.278)
            cushion((0,.251,.747),(.485,.174,.326),'Linen',(-12,0,-1+i),None,.359)
    for x,y,z,a,t,m in [(-1.229,-.086,.769,-18,24,'Copper'),(-.916,-.219,.678,-37,-6,'Stripe'),
                        (.624,-.059,.751,-19,18,'Moss'),(1.199,-.059,.766,-22,-18,'Forest')]:
        cushion((x,y,z),(.278,.289,.124),m,(90+a,7,t),'Ivory',.526)
    # Knitted throw draped over the chaise.
    def throw(u,v):
        r=max(0,(v-.605)/.395)
        return (.622+u*.746+.052*sin(5*v),-.952-.875*min(v,.62)-.039*sin(r*pi*.57),
                .537-.371*r+.014*sin(12*pi*u+v*3)+.017*sin(v*4+u*9))
    grid(54,43,throw,'Moss',(1.5,1.5),True)
    for i in range(31):
        p=Vector(throw(i/30,1))
        beam(p,p+Vector((.004,-.006,-.063)),.003,'Moss',5)

def coffee():
    lathe((0,0,0),[(.318,.006),(.322,.032),(.257,.061),(.216,.292),(.329,.329)],'Walnut',44,1.278)
    for i in range(32):
        a=2*pi*i/32
        beam((.253*cos(a),.325*sin(a),.064),(.216*cos(a),.276*sin(a),.29),.009,'Teak',6)
    with at((0,0,.364)):
        lathe((0,0,0),[(.453,-.036),(.513,-.006),(.528,.012),(.512,.038)],'Marble',54,1.382)
    with at((.046,.276,.405),13):
        stack(2)
    cyl((-.066,-.215,.413),.185,.022,'Walnut',32,bevel=.005)
    with at((-.139,-.204,.424)):mug()
    with at((.027,-.225,.424)):vase(.062,.169,'Jade')

def tv(w,screen='Vista'):
    h=w*9/16
    box((0,0,0),(w+.038,.069,h+.045),'Carbon',.019)
    box((0,-.035,0),(w+.019,.018,h+.022),'Ink',.008)
    picture((0,-.045,0),w,h,screen)
    box((w*.414,-.046,-h*.5-.009),(.014,.003,.002),'Ice')

def lounge_wall():
    box((0,-.041,1.498),(4.461,.081,2.989),'Mocha')
    for i in range(61):
        box((-2.197+i*.073,-.098,1.501),(.047,.054,2.998),'Teak',.004,1,vertical=True,offset=(i*.33,i*.69))
    box((.15,-.131,1.436),(3.274,.026,2.123),'LED',.009)
    box((.15,-.174,1.436),(3.251,.074,2.106),'Travertine',.014)
    with at((0,-.472,.086)):
        cabinet(3.836,.51,.421,1,'Walnut','Walnut')
        box((0,-.047,.477),(1.303,.135,.11),'Carbon',.034,3)
        with at((-1.471,0,.425)):bouquet(.552,'Glaze')
        with at((1.429,.032,.425),-6):stack(4)
    for s in [-1,1]:
        for x in [-.722,.722]:cyl((x*2.38,s*.147-.449,.044),.031,.089,'Bronze')

def mirror():
    box((0,-.032,1.19),(.813,.064,2.202),'Walnut',.031,4)
    box((0,-.066,1.19),(.753,.014,2.141),'Mirror',.006)
    box((0,-.076,.159),(.709,.024,.024),'Bronze',.009)

def bench():
    for x in [-.526,.526]:
        for y in [-.129,.129]:
            beam((x,y,0),(x*.871,y,.412),.025,'Walnut',12,.036)
    box((0,0,.356),(1.211,.406,.071),'Honey',.016)
    for y in [-.129,-.042,.042,.129]:
        box((0,y,.149),(1.022,.056,.021),'Walnut',.007)
    cushion((0,0,.459),(.592,.202,.074),'Forest',factor=.294)
    for x in [-.211,-.095]:
        pebble((x,0,.187),(.051,.121,.024),'Oat',16,8,.75)
        pebble((x,-.053,.214),(.057,.067,.039),'Sage',16,8,.75)

def console():
    cabinet(2.105,.424,.946,1,'Honey','Travertine')
    with at((.74,.061,.949)):bouquet(.581)
    with at((.09,-.024,.949)):stack(2)
    cyl((-.633,0,.986),.132,.064,'Jade',28,bevel=.026)

def bathroom(up=False):
    from config import LEVEL
    z=LEVEL if up else 0
    x=-1.05 if up else 3.99
    zone='ensuite' if up else 'washroom'
    place('rain_shower',x+.695,-4.488,z+.01,180)
    place('wc',x+2.101,-4.858,z+.01,180)
    place('vanity',x+2.498,-3.059,z+.01,-90,zone)
    if up:
        place('towel',x+.74,-2.119,z+1.415)
        button(zone,x+1.298,-2.12,z+1.229)
    else:
        place('towel',x+.009,-2.795,z+1.312,90)
        button(zone,x+2.348,-1.681,z+1.228)
    lamp(zone,x+1.382,-3.561,z+2.718,1.189,3.491,'ffebd5',True)
    lamp(zone,x+2.112,-3.046,z+1.726,.347,1.817,'ffe7c8')
    for y in [-2.798,-4.311]:
        place('downlight',x+1.442,y,z+3,0,zone)

def build():
    kitchen.build()
    make('linen_sectional',sofa,[hit(3.388,1.04,.568),hit(3.388,.369,.51,0,.338,.568),
          hit(1.294,.943,.506,1.066,-.992),hit(.27,1,.177,-1.58,0,.561),hit(.27,1,.177,1.58,0,.561)])
    make('travertine_table',coffee,[hit(.928,1.218,.412)])
    make('media_wall',lounge_wall,[hit(4.438,.243,2.96,0,-.122),hit(3.859,.579,.572,0,-.478)])
    make('lounge_tv',lambda:tv(2.071),[hit(2.111,.097,1.209,0,-.005,-.606)])
    make('floor_mirror',mirror,[hit(.818,.079,2.21,0,-.04,.084)])
    make('shoe_bench',bench,[hit(1.208,.408,.541)])
    make('shoe_cabinet',console,[hit(2.119,.467,.961)])
    make('entry_mat',lambda:rug(1.596,.974,'Wool'))
    make('wool_carpet',lambda:rug(3.413,4.124))
    place('linen_sectional',-2.608,-2.024,0,-90)
    place('wool_carpet',-4.15,-2.058)
    place('travertine_table',-4.312,-1.73,.017)
    wall=place('media_wall',-6.799,-1.931,0,90,'living')
    mounted(wall,'lounge_tv',.126,-.265,1.484)
    place('rubber_tree',-5.578,-4.329)
    place('lamp',-2.427,.124,0,0,'living')
    place('olive',-5.922,.689)
    place('floor_mirror',-1.139,-5.195,0,180)
    place('shoe_bench',1.593,-4.941,0,180)
    place('entry_mat',.183,-4.321)
    place('shoe_cabinet',1.779,-.068,0,-90)
    place('poster_2',2.019,.658,1.817,-90)
    place('poster_0',3.781,.403,1.617,90)
    button('entry',.993,-5.198,1.244,180)
    button('living',-6.793,-4.498,1.285,90)
    lamp('living',-3.519,-1.521,2.698,1.354,4.736,'ffe5ba',True)
    lamp('living',-2.427,.124,1.554,.635,2.991,'ffca87')
    lamp('living',-5.812,-2.233,2.809,.786,4.079,'ffda9c',False,65,-72,-47)
    lamp('entry',.178,-3.818,2.582,1.152,3.867,'ffe1b5',True)
    lamp('entry',.132,-.083,2.721,.76,3.817,'ffdda8')
    lamp('entry',5.123,-.175,2.54,.787,3.611,'ffe2bc',True)
    for zone,xs,ys in [('living',[-5.479,-2.279],[-3.501,-.453]),('entry',[.187],[-3.331,-.348]),
                       ('entry',[5.187],[-.172]),('kitchen',[1.4,4.83],[3.951])]:
        for x in xs:
            for y in ys:place('downlight',x,y,3,0,zone)
    bathroom()
