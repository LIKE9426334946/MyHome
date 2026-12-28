"""Deterministic, seamless surface sets and original artwork.

Only NumPy (included with Blender), zlib and the standard library are needed.
Every surface writes base colour, tangent-space normal and roughness maps.
"""
import numpy as np
import struct
import zlib
import math
from config import ASSETS, TEXEL, SEED

DEST=ASSETS/'textures'
rng=np.random.default_rng(SEED)
pi=math.pi
cos,sin=np.cos,np.sin

def png(name,img):
    DEST.mkdir(exist_ok=True,parents=True)
    data=np.clip(np.rint(img),0,255).astype('uint8')
    h,w=data.shape[:2]
    def chunk(tag,p):
        return struct.pack('!I',len(p))+tag+p+struct.pack('!I',zlib.crc32(tag+p))
    body=b''.join(b'\0'+row.tobytes() for row in data)
    mode=0 if data.ndim==2 else (6 if data.shape[2]==4 else 2)
    stream=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('!2I5B',w,h,8,mode,0,0,0))
    stream+=chunk(b'IDAT',zlib.compress(body,6))+chunk(b'IEND',b'')
    (DEST/(name+'.png')).write_bytes(stream)

def plane(w,h=0):
    global x,y,S,shape
    S=w
    shape=(h or w,w)
    y,x=np.indices(shape,dtype='f')
    x/=w;y/=shape[0]

def noise(nx,ny=None):
    ny=ny or nx
    a=rng.normal(size=(ny,nx)).astype('f')
    u=x*nx;v=y*ny
    i=u.astype('i');j=v.astype('i')
    u-=i;v-=j
    u=u*u*(3-2*u);v=v*v*(3-2*v)
    return (a[j,i]*(1-u)+a[j,(i+1)%nx]*u)*(1-v)+(a[(j+1)%ny,i]*(1-u)+a[(j+1)%ny,(i+1)%nx]*u)*v

def grain():
    return rng.normal(size=shape).astype('f')

def fbm(n=4,octaves=6):
    return sum(noise(n<<i)*(.61**i) for i in range(octaves))

def rgb(color):
    return np.array(list(bytes.fromhex(color)),dtype='f')

def tint(base,t):
    return rgb(base)+t[:,:,None]

def maps(key,albedo,height,rough):
    dx,dy=[(np.roll(height,1,axis)-np.roll(height,-1,axis)) for axis in (1,0)]
    normal=np.stack([dx,-dy,np.ones_like(dx)],axis=2)
    normal/=np.linalg.norm(normal,axis=2,keepdims=True)
    png(key,albedo)
    png(key+'_n',normal*127.5+127.5)
    png(key+'_r',rough)
    print('MAP',key,flush=True)

def timber(floor):
    plane(TEXEL*2 if floor else TEXEL)
    cracks=0
    if floor:
        row=(y*22).astype('i')
        u=(x*2+rng.uniform(0,1,22).astype('f')[row])%2
        splits=np.minimum(np.abs(u-1),np.minimum(u,2-u))*S/2
        seam=np.minimum((y*22)%1,1-((y*22)%1))*S/22
        cracks=np.clip(1.2-np.minimum(splits,seam)*.99,0,1)
        var=rng.uniform(-16,16,(22,2)).astype('f')[row,u.astype('i')]
        bend=rng.uniform(-2,2,(22,2)).astype('f')[row,u.astype('i')]
        bend+=noise(4,33)*.75
    else:
        var=noise(1,13)*5
        bend=noise(3,9)*.83
    knot=noise(5,18)
    phase=2*pi*(y*(181 if floor else 91)+bend+noise(8,57)*.21+.035*noise(29,93))
    ripple=sin(phase+sin(phase*.55)*.6)
    pore=noise(86,660)*3.2+grain()*2.6
    fibers=noise(7,258)*3.2+noise(2,129)*3+noise(33,445)*2.1
    tone=var+fibers+pore+4.5*ripple+3.2*knot-3.8*(1-ripple)**2-70*cracks
    h=(pore+fibers)*.019+ripple*.059-cracks*.88
    c=tint('d1ae86' if floor else 'e8c89f',tone)
    maps('planks' if floor else 'timber',c,h,219-tone*.45+grain()*4)

def fabric():
    plane(TEXEL)
    a=sin(x*2*pi*137+noise(23)*.6)
    b=sin(y*2*pi*131+noise(15)*.7)
    weave=a*b+.26*(a+b)
    n=grain()
    v=weave*6+n*5+noise(4,218)*3+noise(201,3)*2
    h=weave*.49+n*.145
    maps('weave',tint('f4f1eb',v),h,240+n*8)
    stripe=(x*10)%1
    maps('stripe',tint('f3ead5',v-(stripe<.26)*112-((stripe>.32)&(stripe<.38))*72),h,240+n*8)
    img=tint('e3d6c0',v)
    for cx,cy,r,col,th in [(.13,.44,.39,'b7a88e',.042),(.85,.62,.31,'927763',.087),
                           (.85,.62,.38,'9b7c60',.012),(.19,.78,.14,'ab6c4b',.14),
                           (.57,.05,.24,'827f65',.23),(.33,.22,.17,'fef1d8',.05)]:
        d=np.hypot(x-cx,y-cy)
        mask=(d<r)&(d>r-th)
        img[mask]=rgb(col)+v[mask,None]
    trim=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    img[trim<.029]=rgb('b7a687')+v[trim<.029,None]
    img[trim<.018]=rgb('eee3cd')+v[trim<.018,None]
    maps('rug',img,h+.11*grain(),239+n*7)

def masonry():
    plane(TEXEL)
    n=grain()
    f=fbm()
    maps('chalk',tint('f8f7f4',f*1.6+n*2.9),n*.19+noise(260)*.14,245+n*5)
    vein=np.exp(-abs(f)*23)
    stone=f*4.5+noise(50)*1.9+n*2.9-25*vein
    maps('stone',tint('e8e3da',stone),stone*.019,203-stone*.95+n*3)
    seam=np.minimum(np.abs(x*4-np.rint(x*4)),np.abs(y*4-np.rint(y*4)))
    joint=np.clip(1.7-seam*256,0,1)
    tile=stone*.61-joint*92
    maps('tile',tint('e7ded2',tile),tile*.019,213-tile*.57+n*4)
    stem=np.exp(-abs(x-.5)*78)
    vein=2*abs((y*12-abs(x-.5)*7+1.9*(x-.5)**2)%1-.5)
    leaf=vein*16+stem*43+n*3+f*6-31*np.abs(x-.5)
    maps('leaf',tint('ebeec7',leaf),leaf*.042,235-leaf*.59)
    g=n*12+noise(340)*13+noise(147)*7+fbm(9)*9
    lawn=tint('73904b',g);lawn[:,:,0]+=noise(7)*6
    maps('grass',lawn,g*.027,234+n*8)

def wool():
    plane(TEXEL)
    random=np.random.default_rng(6641)
    yarn=sin(169*x*2*pi)*cos(193*y*2*pi)
    thread=random.normal(0,1,shape).astype('f')
    fuzz=thread*6+yarn*6+3*sin(x*2*pi*24)+3*sin(y*2*pi*23)
    h=thread*.086+yarn*.37
    edge=np.minimum(np.minimum(x,1-x),np.minimum(y,1-y))
    diagonal=abs((x*4+y*4)%1-.5)
    other=abs((x*4-y*4)%1-.5)
    pattern=np.minimum(diagonal,other)
    sand=tint('d9cbb0',fuzz)
    stripe=(pattern<.024)|(abs(pattern-.052)<.009)
    stripe&=edge>.064
    sand[stripe]=rgb('aca58e')+fuzz[stripe,None]
    band=(edge<.042)|(abs(edge-.054)<.003)
    sand[band]=rgb('838474')+fuzz[band,None]
    maps('wool',sand,h,238+thread*6)
    blue=tint('344450',fuzz*.72)
    for i in range(5):
        curve=np.hypot(x-.233,y*.628-.159)
        lines=(abs(curve-.27-i*.024)<.004)|(abs(curve-.62-i*.024)<.005)
        blue[lines]=rgb('567070')+fuzz[lines,None]
    maps('denim',blue,h,238+thread*6)

def paint(mask,col):
    canvas[mask]=rgb(col)

def disk(cx,cy,r,col,aspect=1):
    paint(((x-cx)*aspect)**2+(y-cy)**2<r*r,col)

def rect(x1,y1,x2,y2,col):
    canvas[int(y1*shape[0]):int(y2*shape[0]),int(x1*S):int(x2*S)]=rgb(col)

def line(a,b,col,w=.002):
    dx,dy=b[0]-a[0],b[1]-a[1]
    u=np.clip(((x-a[0])*dx+(y-a[1])*dy)/(dx*dx+dy*dy),0,1)
    paint((x-a[0]-u*dx)**2+(y-a[1]-u*dy)**2<w*w,col)

def screens():
    global canvas
    plane(1280,720)
    for key,colors in [('dawn','367b90 fce6bc fde39b 81a6a3 508a88 336d74 24515b 193746'),
                       ('night','172048 d3789a ffb586 794970 4a3866 343456 242744 171a38'),
                       ('orbit','273c52 599893 e2b166 507776 395359 2e464e 253246 1b2330')]:
        c=colors.split()
        grad=(np.minimum(1,y*1.55)**1.3)[:,:,None]
        canvas=rgb(c[0])+(rgb(c[1])-rgb(c[0]))*grad
        if key!='dawn':
            for i in range(420):
                a,b=rng.integers(0,430),rng.integers(0,1280)
                canvas[a:a+i%4,b:b+i%4]=rgb('eaceab')
        disk(.667,.365,.136,c[2],16/9)
        if key=='orbit':
            t=((x-.67)*1.78)**2+(y-.365+(x-.67)*.49)**2*19
            paint((t<.09)&(t>.074)&(y>.365-(x-.67)*.49),'d5d8b4')
        for i,col in enumerate(c[3:]):
            a=.44+i*.094+.075*sin(x*(6+i)+i*2.4)
            for k in range(7):
                a+=np.interp(x[0],np.linspace(0,1,9<<k),rng.normal(0,.041*.64**k,9<<k))
            paint(y>a,col)
        if key=='night':
            for i in range(150):
                a,b=rng.random(),rng.uniform(.62,.87)
                rect(a,b,a+.018,1,'161938')
                for j in range(5):rect(a+.003,b+j*.021,a+.005,b+.003+j*.021,'ffba80')
        png(key,canvas+grain()[:,:,None]*1.7)

    canvas=tint('192733',x*4)
    rect(0,.05,.21,.974,'213343')
    rect(.006,.06,.041,.97,'273c49')
    rect(.21,.05,.99,.108,'273749')
    rect(.21,.05,.39,.108,'35465b')
    rect(0,.97,1,1,'31838c')
    for i in range(25):
        h=.11+i*.029
        rect(.065,h,.151+rng.random()*.04,h+.009,'78919e')
        rect(.052,h,.059,h+.01,'edb46c')
    cols=['d28777','d4c090','84bec5','d6dcde','c0a2d5']
    for i in range(27):
        h=.15+i*.029
        rect(.232,h,.243,h+.007,'607583')
        start=.27+(i%9<6)*.035+(i%9<4)*.035
        if i%9==8:continue
        for j in range(rng.integers(2,9)):
            w=.009+rng.random()*.058
            rect(start,h,start+w,h+.009,rng.choice(cols))
            start+=w+.011
        rect(.92,.139+i*.009,.92+(start-.3)*.079,.144+i*.009,'668397')
    png('editor',canvas)
    canvas=tint('fbfbf5',x*2)
    for i in range(10):
        rect(.606,.13+i*.073,.61,.16+i*.073,'345d61')
        rect(.62,.14+i*.073,.74+rng.uniform(0,.12),.146+i*.073,'345d61')
    for a,b in [((.1,.55),(.32,.31)),((.32,.31),(.51,.49)),((.51,.49),(.28,.75)),
                ((.28,.75),(.1,.55)),((.19,.45),(.38,.63)),((.23,.58),(.43,.37))]:
        for d in (0,-.13):line((a[0],a[1]+d),(b[0],b[1]+d),'447281',.003)
        line(a,(a[0],a[1]-.13),'447281',.003)
    for i,c in enumerate(['efb67a','f4dc80','9dcabd']):
        rect(.25+i*.1,.796,.33+i*.1,.924,c)
    png('board',canvas)

def art():
    global canvas
    plane(800,1024)
    for name,colors in [('dunes','f3e6ca c4643b d9b483 9b9270 52635b 233c39'),
                        ('cliffs','e5ddca f8cd85 a8b6b1 709095 426269 2f4b50'),
                        ('botany','f2e2cf d1845d 9d9f73 46685b 324c40 1d423a')]:
        c=colors.split()
        canvas=tint(c[0],grain())
        disk(.67,.282,.134,c[1],.78)
        if name=='botany':
            for j in range(3):
                for i in range(10):
                    a=.37*i;jx=.18+j*.286+.107*sin(a)
                    cy=.82-i*.054-.1*sin(j)
                    dx=(x-jx)*.78;dy=y-cy
                    s=(-1)**i
                    paint(((dx+.06*s)*.81-(dy+.05)*s*.59)**2/.012+((dx+.06*s)*.59+(dy+.05)*.81*s)**2/.0016<1,c[2+j])
                    disk(jx,cy,.012,c[4])
                line((.18+j*.286,.82-.1*sin(j)),(.21+j*.286,.92),c[4],.003)
        else:
            for i in range(4):
                line_y=.4+i*.132+.091*sin(x*(4+i)+i*3)+.033*cos(11*x+5*i)
                paint(y>line_y+noise(27,1)*.007,c[i+2])
            for i in range(15):
                yy=.77+.009*i+.026*sin(7*x)
                paint((abs(y-yy)<.0014)&(x>.14)&(x<.82),'d4bb8c')
        paint((x<.068)|(x>.932)|(y<.051)|(y>.949),'fff8ea')
        png(name,canvas+grain()[:,:,None]*4.6)

def leaves():
    rand=np.random.default_rng(SEED+27)
    data=np.full((512,512,4),255,dtype='uint8')
    data[:,:,3]=0
    yy,xx=np.indices((512,512),dtype='f')
    for i in range(243):
        a=rand.uniform(0,2*pi)
        r=rand.uniform(.03,1)**.62
        cx=256+197*cos(a)*r
        cy=256+204*sin(a)*r
        a+=rand.normal(0,1.01)
        w=rand.uniform(16,43)
        h=w*rand.uniform(.26,.64)
        u=(xx-cx)*cos(a)+(yy-cy)*sin(a)
        v=(yy-cy)*cos(a)-(xx-cx)*sin(a)
        mask=(abs(u/w)**1.4+(v/h)**2)<1.0
        tone=rand.uniform(149,238)
        lum=np.clip(tone+v[mask]/h*21,0,255).astype('uint8')
        data[mask,:3]=lum[:,None]
        data[mask,3]=255
    png('leaves',data)

def build():
    for floor in [False,True]:timber(floor)
    fabric()
    masonry()
    art()
    screens()
    leaves()
    wool()
