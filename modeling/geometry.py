"""Small parametric mesh toolkit. All dimensions are in metres.

Primitives append to the current asset. One mesh per GLB, with a surface for
each material. This keeps even a bookcase of 200 books inexpensive to draw.
"""
import math
from math import sin, cos, pi, radians, atan2, sqrt
from contextlib import contextmanager
import random
from pathlib import Path

import bpy
from mathutils import Matrix, Vector, Euler
from config import ASSETS, SEED
from palette import materials

IDENTITY = Matrix.Identity(4)
X,Y,Z = (Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)])
rng = random.Random(SEED)
T = IDENTITY
stats = {}

def begin(name):
    global verts, faces, uvs, slots, indices, T, model, normals
    model=name
    verts,faces,uvs,slots,indices,normals=[],[],[],{},[],[]
    T = IDENTITY
    rng.seed(name+str(SEED))

@contextmanager
def at(center=(0,0,0), rot=(0,0,0)):
    global T
    if isinstance(rot,(int,float)):
        rot=(0,0,rot)
    old=T
    T=old @ Matrix.Translation(Vector(center)) @ Euler(tuple(map(radians,rot)),'XYZ').to_matrix().to_4x4()
    try:
        yield
    finally:
        T=old

def mesh(v,f,m,uv=None,nor=None):
    assert m in materials,m
    offset=len(verts)
    slot=slots.setdefault(m,len(slots))
    verts.extend(T @ Vector(p) for p in v)
    indices.extend([slot]*len(f))
    faces.extend(tuple(i+offset for i in face) for face in f)
    if nor is not None:
        rot=T.to_3x3()
        normals.extend((rot @ Vector(n)).normalized() for n in nor)
    else:
        normals.extend([(0,0,0)]*len(v))
    if uv is not None:
        uvs.extend(uv[i] for face in f for i in face)
    else:
        for face in f:
            a,b,c=[Vector(v[j]) for j in face[:3]]
            normal=(b-a).cross(c-a)
            axis=max(range(3),key=lambda j:abs(normal[j]))
            u,w=[j for j in range(3) if j!=axis]
            uvs.extend((v[i][u],v[i][w]) for i in face)

def box(c,size,m,r=0,n=2,uvscale=1,vertical=False,offset=(0,0)):
    """Rounded cuboid. Analytic normals keep bevel joins smooth."""
    h=Vector(size)*.5
    assert min(h)>0,(model,c,size)
    r=min(r,min(h)*.998)
    with at(c):
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            for s in [-1,1]:
                v,f,uv,nor=[],[],[],[]
                def samples(a):
                    if not r:return [-a,a]
                    return [-a+r*l/n for l in range(n+1)]+[a-r+r*l/n for l in range(n+1)]
                a,b=samples(h[i]),samples(h[j])
                for l,w in enumerate(b):
                    for t,u in enumerate(a):
                        p=Vector((0,0,0))
                        p[k]=s*h[k];p[i]=u;p[j]=w
                        o=Vector(tuple(max(-h[d]+r,min(h[d]-r,p[d])) for d in range(3)))
                        normal=(p-o).normalized()
                        if r:p=o+normal*r
                        else: normal[k]=s
                        v.append(p);nor.append(normal)
                        x,y= (p.x,p.y) if k==2 else (p[1-k],p.z)
                        if vertical:x,y=y,x
                        uv.append((x*uvscale+offset[0],y*uvscale+offset[1]))
                        if l*t:
                            q=len(v)-1
                            face=(q-len(a)-1,q-len(a),q,q-1)
                            f.append(face if s>0 else face[::-1])
                mesh(v,f,m,uv,nor)

def bounds(x0,x1,y0,y1,z0,z1,m,r=0,**kwargs):
    box(((x0+x1)*.5,(y0+y1)*.5,(z0+z1)*.5),(x1-x0,y1-y0,z1-z0),m,r,**kwargs)

def grid(cols,rows,point,m,tex=(1,1),flip=False):
    v,uv,f=[],[],[]
    for j in range(rows+1):
        for i in range(cols+1):
            a=i/cols;b=j/rows
            v.append(point(a,b))
            uv.append((a*tex[0],b*tex[1]))
            if i*j:
                q=len(v)-1
                face=(q-cols-2,q-cols-1,q,q-1)
                f.append(face[::-1] if flip else face)
    mesh(v,f,m,uv)

def picture(c,w,h,m):
    # Local front points towards -Y
    grid(1,1,lambda u,v:(c[0]+(u-.5)*w,c[1],c[2]+(v-.5)*h),m)

def lathe(c,profile,m,n=32,oval=1,cap=True):
    """Revolve (radius, height) section from bottom to top."""
    with at(c):
        v=[];uv=[];f=[];d=0
        for j,(r,z) in enumerate(profile):
            if j:d+=math.dist(profile[j-1],profile[j])
            for i in range(n):
                a=2*pi*i/n
                v.append((r*cos(a),oval*r*sin(a),z))
                uv.append((a*r,d))
                if j:
                    p=j*n+i;q=j*n+(i+1)%n
                    f.append((p-n,q-n,q,p))
        mesh(v,f,m,uv)
        if cap:
            for ring,s in [(v[:n],-1),(v[-n:],1)]:
                if abs(ring[0][0])<.00001: continue
                mesh(ring,[tuple(range(n))[::s]],m)

def cyl(c,r,h,m,n=24,rt=None,bevel=0):
    rt=rt if rt is not None else r
    b=min(bevel,h*.44,r*.7,rt*.7)
    if b:
        p=[(r-b,-h/2),(r-b*.28,-h/2+b*.28),(r,-h/2+b),
           (rt,h/2-b),(rt-b*.28,h/2-b*.28),(rt-b,h/2)]
    else:p=[(r,-h/2),(rt,h/2)]
    lathe(c,p,m,n)

def beam(a,b,r,m,n=12,rt=None):
    a=Vector(a);d=Vector(b)-a
    with at(a+d*.5,(0,math.degrees(atan2(math.hypot(d.x,d.y),d.z)),math.degrees(atan2(d.y,d.x)))):
        cyl((0,0,0),r,d.length,m,n,rt)

def tube(points,r,m,n=8,closed=False):
    pts=list(map(Vector,points))
    count=len(pts)
    f=[];v=[];uv=[];dist=0
    prev=None
    for i,p in enumerate(pts):
        a=pts[i-1] if i or closed else p
        b=pts[(i+1)%count] if i<count-1 or closed else p
        tangent=(b-a).normalized()
        if prev is None:prev=Z if abs(tangent.z)<.96 else Y
        right=tangent.cross(prev).normalized()
        prev=right.cross(tangent).normalized()
        if i:dist+=(p-a).length
        for j in range(n):
            phi=j*2*pi/n
            v.append(p+r*(cos(phi)*prev+sin(phi)*right))
            uv.append((phi*r,dist))
            if i or closed:
                k=(i-1)%count
                q=(j+1)%n
                f.append((k*n+j,k*n+q,i*n+q,i*n+j))
    mesh(v,f,m,uv)

def hoop(c,r,t,m,n=40,oval=1):
    tube([(c[0]+r*cos(2*pi*i/n),c[1]+r*oval*sin(2*pi*i/n),c[2]) for i in range(n)],t,m,8,True)

def power(x,p):
    return math.copysign(abs(x)**p,x)

def pebble(c,rad,m,n=24,rows=14,soft=1,wave=0):
    """Superellipsoid with pinched edges for fabric and upholstery."""
    if isinstance(rad,(float,int)):rad=(rad,rad,rad)
    v=[];f=[];uv=[]
    with at(c):
        for j in range(rows+1):
            a=(j/rows-.5)*(pi-.0002)
            for i in range(n):
                b=2*pi*i/n
                t=power(cos(a),soft)
                x,y,z=t*power(cos(b),soft),t*power(sin(b),soft),power(sin(a),soft)
                p=1+wave*(.50*sin(7*b+3*a)+.25*sin(13*b-5*a)+.25*sin(18*b+9*a))*cos(a)
                v.append((x*rad[0]*p,y*rad[1]*p,z*rad[2]*(p+.25*wave*sin(x*8+y*5))))
                uv.append((b*rad[0],a*rad[2]))
                if j:
                    l=n*j+i;q=n*j+(i+1)%n
                    f.append((l-n,q-n,q,l))
        mesh(v,f,m,uv)
        for ring,s in [(v[:n],-1),(v[-n:],1)]:
            mesh(ring,[tuple(range(n))[::s]],m)

def finish():
    assert verts and faces,model
    path=ASSETS/'models'/f'{model}.glb'
    path.parent.mkdir(parents=True,exist_ok=True)
    data=bpy.data.meshes.new(model)
    data.from_pydata(verts,[],faces)
    obj=bpy.data.objects.new(model,data)
    bpy.context.collection.objects.link(obj)
    for key in slots:
        mat=bpy.data.materials.get(key)
        if mat is None:
            spec=materials[key]
            mat=bpy.data.materials.new(key)
            mat.use_nodes=True
            node=mat.node_tree.nodes.get('Principled BSDF')
            col=bytes.fromhex(spec['color'])
            node.inputs['Base Color'].default_value=tuple((ch/255)**2.2 for ch in col)+(spec.get('alpha',1),)
            node.inputs['Roughness'].default_value=spec['rough']
            node.inputs['Metallic'].default_value=spec['metal']
            if 'alpha' in spec:mat.surface_render_method='BLENDED'
        data.materials.append(mat)
    data.polygons.foreach_set('material_index',indices)
    data.polygons.foreach_set('use_smooth',[True]*len(faces))
    layer=data.uv_layers.new(name="Surface")
    layer.data.foreach_set('uv',[x for pair in uvs for x in pair])
    data.update()
    data.normals_split_custom_set_from_vertices(normals)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    status=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
         export_texcoords=True,export_normals=True,export_materials='EXPORT',export_yup=True,
         export_animations=False,export_cameras=False,export_lights=False,export_extras=False)
    assert 'FINISHED' in status,status
    stats[model] = [len(verts),sum(len(f)-2 for f in faces),len(slots)]
    print("MODEL",model,*stats[model],flush=True)
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(data)
