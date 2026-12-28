"""Cabinets, plumbing and objects repeated on both floors."""
from details import *
from kit import make,hit

def cabinet(w,d,h,drawers=2,wood='Teak',top='Marble',recess=False):
    box((0,0,.052),(w-.122,d-.079,.104),'Mocha',.009)
    body_h = h-.138-(.178 if recess else 0)
    box((0,.016,.102+body_h/2),(w-.018,d-.032,body_h),'Mocha',.009)
    if recess:
        for side in [-1,1]:
            box((side*(w/2-.025),0,h-.129),(.038,d-.021,.192),wood,.005)
    n=max(1,round(w/.65))
    rw=w/n
    rh=(h-.149)/drawers
    for i in range(n):
        x=(i+.5)*rw-w/2
        for j in range(drawers):
            z=.105+rh*(j+.5)
            box((x,-d/2+.008,z),(rw-.009,.037,rh-.011),wood,.006,vertical=drawers==1,offset=(i*.271,j*.217))
            box((x,-d/2-.024,z+rh*.26),(.128,.03,.012),'Bronze',.004)
    if top:box((0,0,h-.022),(w+.027,d+.052,.044),top,.008)

def tap(z=.9,x=0,y=.166,h=.315):
    tube([(x,y,z),(x,y,z+.71*h),(x,y-.012,z+.884*h),(x,y-.047,z+.977*h),
          (x,y-.108,z+h),(x,y-.146,z+.937*h),(x,y-.175,z+h*.837),(x,y-.175,z+.648*h)],.014,'Steel',12)
    cyl((x,y,z+.041),.023,.082,'Steel')
    beam((x,y,z+.06),(x+.075,y,z+.106),.009,'Nickel')

def vanity():
    cabinet(1.19,.556,.804,2,'Teak','Travertine')
    lathe((0,-.06,.804),[(.191,0),(.266,.039),(.309,.111),(.315,.147),(.294,.147),
                          (.278,.121),(.239,.069),(.134,.038),(.02,.032)],'Snow',44,.64)
    cyl((0,-.06,.837),.024,.003,'Steel')
    tap(.804,0,.188,.36)
    cyl((-.46,-.046,.88),.048,.15,'Jade',20,bevel=.009)
    cyl((-.46,-.046,.968),.014,.046,'Brass')
    box((-.44,-.046,.994),(.066,.014,.008),'Brass',.003)
    with at((.444,.066,.804)):plant(.289,.072,'Glaze',10)
    with at((0,.24,1.659),(90,0,0)):
        cyl((0,0,0),.517,.054,'Bronze',64,bevel=.011)
        cyl((0,0,.029),.483,.01,'Mirror',64)
        hoop((0,0,.032),.497,.01,'Halo',64)

def toilet():
    lathe((0,-.074,0),[(.139,0),(.153,.047),(.12,.21),(.165,.288),(.196,.365),(.194,.399),(.16,.399),
                         (.142,.309),(.071,.216)],'Snow',36,1.315)
    pebble((0,.188,.244),(.167,.154,.246),'White',24,14,.53)
    pebble((0,.203,.584),(.217,.11,.207),'Snow',28,18,.28)
    box((0,.206,.782),(.426,.212,.038),'Snow',.018,4)
    cyl((0,.209,.803),.041,.006,'Steel')
    cyl((-.015,.209,.807),.019,.002,'Nickel')
    with at((0,-.075,.427)):
        hoop((0,0,-.007),.17,.025,'White',40,1.33)
        pebble((0,0,.032),(.201,.261,.021),'Snow',40,12,.764)
    beam((-.14,.119,.424),(.14,.119,.424),.024,'Steel')

def shower():
    box((0,0,.021),(1.272,1.367,.042),'Tile',.017)
    for s in [-1,1]:
        box((s*.624,0,1.114),(.018,1.34,2.171),'Shower')
        for y in [-.66,.66]:
            cyl((s*.624,y,1.112),.017,2.194,'Carbon',10)
        for z in [.055,2.189]:
            box((s*.624,0,z),(.033,1.376,.039),'Carbon',.005)
    box((-.436,-.661,1.11),(.376,.013,2.13),'Shower')
    cyl((-.248,-.661,1.12),.011,2.15,'Carbon')
    box((0,-.661,2.19),(1.26,.035,.036),'Carbon',.005)
    box((0,.66,1.11),(1.24,.04,2.148),'PoolTile')
    box((0,.56,.947),(.359,.123,.077),'Steel',.023)
    tube([(0,.55,.933),(0,.55,2.08),(0,.52,2.171),(0,.451,2.19),(0,.159,2.19),(0,.13,2.14)],.017,'Steel',12)
    cyl((0,.13,2.121),.158,.027,'Steel',40,bevel=.009)
    cyl((0,.13,2.107),.136,.01,'Carbon',36)
    tube([(-.11,.549,.926),(-.139,.386,.57),(-.234,.368,.51),(-.312,.423,.623),(-.341,.53,1.37)],.009,'Steel',8)
    beam((-.341,.53,1.17),(-.341,.461,1.548),.021,'Steel')
    with at((-.341,.458,1.553),(69,0,0)):cyl((0,0,0),.06,.022,'Steel')
    box((0,.278,.046),(.279,.049,.008),'Nickel')
    for j in range(9):box((-.1+.025*j,.278,.051),(.006,.032,.003),'Carbon')

def towel():
    beam((-.31,-.089,0),(.31,-.089,0),.013,'Bronze')
    for x in [-.29,.29]:beam((x,-.089,0),(x,0,0),.016,'Bronze')
    grid(28,26,lambda u,v:((u-.5)*.416,-.098-.009*cos(29*u)-.026*v,-.51+.539*v+.01*cos(13*u)*(1-v)),'Stripe',(.54,.6))

def build():
    make('vanity',vanity,[hit(1.206,.592,.95),hit(1.02,.097,1.052,0,.232,1.123)])
    make('wc',toilet,[hit(.434,.657,.504),hit(.434,.215,.32,0,.203,.504)])
    make('rain_shower',shower,[hit(.034,1.36,2.211,x) for x in [-.628,.628]]+
         [hit(.376,.029,2.187,-.436,-.661),hit(1.23,.061,2.19,0,.649),hit(.361,.178,.119,0,.541,.88)])
    make('towel',towel)
    make('switch',switch)
    make('fern',plant,[hit(.48,.48,.77)])
    make('rubber_tree',lambda:plant(2.014,.245,'Terracotta',41,.713),[hit(.49,.49,1.161)])
    make('dracaena',lambda:plant(1.853,.204,'Sage',31,.60),[hit(.411,.411,.858)])
    make('olive',lambda:plant(1.23,.202,'Sage',26),[hit(.421,.421,.608)])
    make('small_rug',lambda:rug(2.78,1.82))
    make('indigo_rug',lambda:rug(2.588,1.744,'Denim'))
    make('woven_rug',lambda:rug(3.521,4.254,'Wool'))
    make('lamp',floor_lamp,[hit(.33,.33,.115),hit(.078,.078,1.68),hit(.412,.412,.349,0,0,1.408)])
    for i,key in enumerate(['Print','Print2','Print3']):
        make('poster_'+str(i),lambda:art(.971,1.298,key),[hit(.972,.05,1.30,0,-.025,-.65)])
    make('globe',lambda:pendant(2.12,.251))
    def downlight():
        cyl((0,0,-.008),.088,.016,'White',32,bevel=.005)
        cyl((0,0,-.017),.067,.009,'Halo',32)
    make('downlight',downlight)
