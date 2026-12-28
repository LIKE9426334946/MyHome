"""Custom joinery, two independent workstations, task seating and library."""
from details import *
from kit import make,place,hit,lamp,button,mounted
from config import LEVEL,MASTER_X,MASTER_Y,WEST,NORTH

def library():
    for k in range(5):
        box(((k-2)*.94,0,1.27),(.04,.408,2.54),'Walnut',.005,vertical=True)
    box((0,.194,1.27),(3.79,.021,2.54),'Mocha',.004)
    for height in [.052,.508,.902,1.296,1.69,2.084,2.508]:
        box((0,0,height),(3.78,.39,.036),'Walnut',.005)
    for i in range(4):
        x=(i-1.5)*.94
        for s in [-1,1]:
            box((x+s*.226,-.185,.28),(.446,.036,.418),'Teak',.006,vertical=True)
            box((x+s*.026,-.219,.394),(.009,.038,.105),'Bronze',.004)
        for j in range(5):
            z=.526+.394*j
            with at((x,-.042,z)):
                if (i,j) in [(1,2),(3,1),(0,4)]:
                    with at((-.179,0,0)):vase(.09,.312,'Jade' if i==1 else 'Glaze')
                    with at((.14,-.008,0)):stack(5,.284)
                elif (i,j) in [(0,1),(2,3),(3,4)]:
                    books(-.42,-.03)
                    with at((.19,0,0)):plant(.301,.071,'Terracotta',10)
                elif (i,j) in [(2,1),(1,4)]:
                    with at((-.193,0,0)):stack(4,.305)
                    books(.012,.438)
                else:
                    books(-.435,.433)
            box((x,-.159,z+.35),(.87,.013,.009),'LED',.002,1)

def desk(w=2.66,d=.93):
    box((0,0,.734),(w,d,.075),'Teak',.023,4)
    box((0,.029,.680),(w-.159,d-.176,.043),'Mocha',.009)
    for s in [-1,1]:
        x=s*(w/2-.173)
        for k in [-1,1]:
            beam((x+s*.046,k*(d*.5-.071),.031),(x,k*(d*.5-.208),.68),.037,'Walnut',14,.062)
            cyl((x+s*.046,k*(d*.5-.071),.019),.037,.038,'Brass')
        beam((x+s*.031,-.312,.145),(x+s*.031,.312,.145),.023,'Carbon')
    box((0,d*.5-.11,.48),(w-.314,.038,.25),'Walnut',.009)
    box((0,d*.5-.164,.564),(w-.374,.13,.035),'Carbon',.011)
    if w>2:
        with at((.806,.04,0)):
            box((0,0,.085),(.445,.6,.129),'Mocha',.017)
            box((0,0,.379),(.508,.668,.558),'Walnut',.016,vertical=True)
            for i in range(3):
                box((0,-.341,.21+.18*i),(.487,.039,.168),'Teak',.006)
                box((0,-.373,.253+.18*i),(.126,.024,.01),'Brass',.004)
    cyl((0,.33,.772),.049,.004,'Black')

def monitor(w=.714,screen='Vista'):
    h=w*.5625
    box((0,.028,.013),(.267,.196,.026),'Carbon',.012,3)
    cyl((0,.086,.178),.024,.342,'Carbon')
    cyl((0,.086,.117),.027,.041,'Bronze')
    box((0,.038,.335),(w*.57,.048,h*.54),'Carbon',.023)
    box((0,0,.346),(w+.022,.033,h+.029),'Ink',.012,3)
    picture((0,-.0168,.348),w,h,screen)
    box((.427*w,-.0172,.346-h/2-.006),(.014,.002,.002),'Ice')
    tube([(0,.062,.35),(.08,.091,.16),(.139,.142,.026),(.211,.16,.005)],.004,'Black')

def keyboard(game=False):
    box((0,0,.012),(.472,.181,.024),'Carbon',.01)
    box((0,0,.026),(.456,.172,.006),'Violet' if game else 'Fog',.002)
    for j in range(6):
        for i in range(20):
            if i in [14,15] and (i==14 or j in [2,3]):continue
            if j==0 and 4<=i<=8:continue
            wide=j==0 and i==3
            x=-.213+.0222*i+(.0555 if wide else 0)
            shade='Black' if game else ('Cloud' if i<13 and j<5 else 'Sage')
            if (i==0 and j==5) or (i==13 and j==2):shade='Clay'
            box((x,(j-2.5)*.027,.035),(.131 if wide else .0205,.023,.014),shade,.003,1)
            if not wide:box((x-.003,(j-2.5)*.027+.003,.0422),(.004,.002,.0005),'White' if game else 'Carbon')
    pebble((.342,-.014,.023),(.04,.067,.026),'Black' if game else 'White',20,14,.75)
    box((.342,.014,.047),(.008,.029,.008),'SteelDoor',.003)
    box((.342,.034,.041),(.001,.029,.004),'Carbon')

def tower(game=False):
    led='Violet' if game else 'Ice'
    for x in [-.087,.087]:
        for y in [-.162,.162]:cyl((x,y,.012),.022,.024,'Carbon')
    box((0,0,.255),(.244,.46,.468),'Black',.014,3)
    box((0,-.233,.255),(.224,.011,.432),'SteelDoor',.005)
    for z in [.132,.264,.396]:
        with at((0,-.242,z),(90,0,0)):
            cyl((0,0,0),.064,.01,'Black',32)
            for k in range(9):
                with at(rot=k*40+11):pebble((.031,0,.006),(.026,.011,.003),'Carbon',10,5)
            hoop((0,0,.012),.056,.003,led,32)
            cyl((0,0,.011),.014,.01,'Carbon')
    box((-.123,0,.26),(.005,.398,.377),'TVglass',.002)
    for k in range(4):
        box((-.127,.021+.019*k,.31),(.004,.009,.098),led,.001)
    for k in range(2):
        box((-.129,.01,.171+k*.047),(.01,.263,.033),'SteelDoor',.004)
        box((-.135,.01,.177+k*.047),(.002,.137,.005),led)
    cyl((.073,-.147,.49),.015,.003,led)
    for t in [-.031,0]:box((t,-.152,.49),(.016,.008,.003),'Nickel')

def task_light():
    cyl((0,0,.015),.097,.03,'Forest',36,bevel=.008)
    for y in [-.019,.019]:
        beam((0,y,.028),(-.142,y,.331),.008,'Bronze')
        beam((-.142,y,.331),(.114,y,.54),.008,'Bronze')
    for x,z in [(0,.04),(-.142,.331),(.114,.54)]:
        beam((x,-.037,z),(x,.037,z),.019,'Carbon')
    with at((.166,0,.478),(0,-35,0)):
        lathe((0,0,0),[(.093,-.066),(.094,-.055),(.055,.024),(.029,.087)],'Forest')
        cyl((0,0,-.067),.089,.006,'Bulb')
        hoop((0,0,-.063),.093,.005,'Brass')

def inputs(game=False):
    box((0,0,.003),(.985,.35,.006),'Midnight' if game else 'Forest',.002)
    with at((-.07,0,.006)):keyboard(game)

def workstation(x,y,z,angle,game=False):
    support=place('game_station' if game else 'studio_desk',x,y,z,angle)
    h=.772
    mounted(support,'game_controls' if game else 'mechanical_keys',-.127,-.164,h)
    mounted(support,'rgb_tower' if game else 'tower',.738 if game else 1.038,.053,h)
    if game:
        mounted(support,'ultrawide',-.129,.153,h)
    else:
        mounted(support,'code_monitor',.289,.193,h,-12)
        mounted(support,'landscape_monitor',-.473,.193,h,12)
        mounted(support,'articulated_light',-.947,.067,h,-25,'study')
        mounted(support,'notebooks',-.902,-.22,h,8)
        mounted(support,'tea_cup',.531,-.202,h)

def chair(game=False):
    fabric='Midnight' if game else 'Forest'
    trim='Violet' if game else 'Carbon'
    for a in range(0,360,72):
        with at(rot=a):
            beam((0,0,.172),(.301,0,.089),.033,'SteelDoor',10,.022)
            cyl((.302,0,.077),.021,.047,'Nickel',12)
            for s in [-1,1]:
                beam((.301,s*.005,.04),(.301,s*.029,.04),.041,'Carbon')
    cyl((0,0,.251),.051,.25,'Carbon')
    cyl((0,0,.363),.032,.16,'Steel')
    box((0,0,.436),(.382,.406,.064),'Carbon',.031,3)
    cushion((0,-.032,.497),(.267,.267,.067),fabric,edge='Carbon',factor=.4)
    for s in [-1,1]:
        cube=[(s*.18,.057,.433),(s*.298,.035,.489),(s*.305,.01,.676)]
        tube(cube,.022,'Carbon')
        box((s*.307,0,.68),(.08,.25,.042),'Carbon',.02,4)
        tube([(0,.194,.405),(.21*s,.24,.55),(.241*s,.273,.853),(.192*s,.347,1.067)],.024,'Carbon',10)
    with at((0,.276,.837),(-12,0,0)):
        cushion((0,0,0),(.248,.061,.29),fabric,(0,0,0),None,.52)
        for k in range(17):
            x=(k-8)*.023
            beam((x,-.061,-.19),(x,-.061,.187),.003,'Ink',6)
        pebble((0,-.064,-.166),(.23,.052,.074),'Carbon',24,12,.61)
        for s in [-1,1]:beam((s*.054,0,.21),(s*.054,0,.382),.013,'Nickel')
        cushion((0,-.037,.375),(.174,.065,.085),fabric,edge=trim)

def whiteboard():
    box((0,-.021,0),(1.622,.042,.943),'Nickel',.018)
    picture((0,-.043,0),1.583,.89,'Board')
    box((0,-.065,-.443),(.536,.071,.014),'Steel',.006)
    for k,m in enumerate(['Jade','Carbon','Wine']):
        beam((-.22+k*.15,-.069,-.426),(-.101+k*.15,-.069,-.426),.009,m)

def build():
    make('walnut_library',library,[hit(3.81,.43,2.54)])
    make('studio_desk',desk,[hit(2.655,.929,.771)])
    make('game_station',lambda:desk(1.88,.782),[hit(1.88,.782,.772)])
    for model,w,screen in [('ultrawide',.916,'Night'),('code_monitor',.716,'Editor'),('landscape_monitor',.716,'Vista')]:
        make(model,lambda:monitor(w,screen),[hit(w+.022,.086,w*.5625+.029,0,.021,.331-w*.28125)])
    for game in [False,True]:
        make('rgb_tower' if game else 'tower',lambda:tower(game),[hit(.246,.478,.485)])
        make('game_controls' if game else 'mechanical_keys',lambda:inputs(game))
    make('articulated_light',task_light,[hit(.245,.154,.552)])
    make('notebooks',lambda:stack(2,.276))
    make('tea_cup',lambda:mug(m='Sage'))
    for model,game in [('task_chair',False),('gaming_chair',True)]:
        make(model,lambda:chair(game),[hit(.635,.596,.72),hit(.49,.21,.544,0,.291,.72)])
    make('whiteboard',whiteboard,[hit(1.62,.05,.94,0,-.023,-.47)])
    z=LEVEL
    place('walnut_library',-4.053,MASTER_Y+.299,z,180,'study')
    workstation(-4.54,4.575,z,0)
    place('task_chair',-4.699,3.481,z+.015,161)
    place('whiteboard',MASTER_X-.074,4.128,z+1.62,-90)
    place('fern',-1.906,4.618,z)
    place('dracaena',-6.205,1.924,z)
    place('small_rug',-4.474,3.391,z)
    button('study',MASTER_X-.075,1.771,z+1.28,-90)
    lamp('study',-4.14,3.21,z+2.781,1.2,4.58,'ffe6c3',True)
    lamp('study',-5.258,4.51,z+1.15,.43,1.86,'ffce87',spot=59,pitch=-68)
    lamp('study',-4.42,2.52,z+2.6,.87,3.29,'ffd39c',spot=66,pitch=-46,yaw=180)
