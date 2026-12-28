"""Bridge from parametric models to replaceable PackedScenes and a floor plan."""
import json
import math
from geometry import begin,finish,stats
from palette import materials
from config import ROOT,ASSETS

models={}
layout={"building":[],"furniture":[],"garden":[],"doors":[],"switches":[],"lights":[]}
selection=set()
section='furniture'
controls={
    'lamp':[0,1.567,0],
    'bedside_lamp':[0,.321,0],
    'articulated_light':[.158,.424,0],
    'globe':[0,2.137,0],
}

def fmt(x): return f'{x:.6f}'.rstrip('0').rstrip('.') or '0'
def vec(v):return 'Vector3('+', '.join(fmt(x) for x in v)+')'
def point(x,y,z):return [round(x,5),round(z,5),round(-y,5)]
def write(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(data+'\n',encoding='utf-8',newline='\n')

def hit(w,d,h,x=0,y=0,z=0,angle=0,tilt=0):
    assert min(w,d,h)>0
    return (point(x,y,z+h/2),[w,h,d],[tilt,angle,0])

def scene(name,shapes,kind,solids):
    lines=['[gd_scene format=3]','',
           f'[ext_resource type="PackedScene" path="res://assets/models/{name}.glb" id="1"]',
           '[ext_resource type="Script" path="res://scripts/world/asset.gd" id="2"]','']
    for i,(_,size,_) in enumerate(shapes):
        lines += [f'[sub_resource type="BoxShape3D" id="Shape_{i}"]','size = '+vec(size),'']
    for i,(_,size,_) in enumerate(solids):
        # Only opaque spans occlude. Shrink the proxy slightly to avoid edge popping.
        lines += [f'[sub_resource type="BoxOccluder3D" id="Solid_{i}"]',
                  'size = '+vec([v*.985 for v in size]),'']
    root = 'AnimatableBody3D' if kind=='doors' else ('StaticBody3D' if shapes else 'Node3D')
    lines += [f'[node name="{name}" type="{root}"]','script = ExtResource("2")']
    if kind=='doors':lines+=['sync_to_physics = false']
    lines += ['','[node name="Visual" parent="." instance=ExtResource("1")]']
    for i,(c,_,rot) in enumerate(shapes):
        lines+=['',f'[node name="Collision_{i}" type="CollisionShape3D" parent="."]',
                'position = '+vec(c),'rotation_degrees = '+vec(rot),f'shape = SubResource("Shape_{i}")']
    for i,(c,_,rot) in enumerate(solids):
        lines+=['',f'[node name="Opaque_{i}" type="OccluderInstance3D" parent="."]',
                'position = '+vec(c),'rotation_degrees = '+vec(rot),f'occluder = SubResource("Solid_{i}")']
    write(ROOT/'scenes'/kind/(name+'.tscn'),'\n'.join(lines))

def make(name,draw,shapes=None,kind=None,solids=()):
    kind=kind or section
    assert name not in models,name
    models[name]=f'res://scenes/{kind}/{name}.tscn'
    if not selection or name in selection or not (ASSETS/'models'/(name+'.glb')).exists():
        begin(name)
        draw()
        finish()
    if callable(shapes):shapes=shapes()
    scene(name,shapes or [],kind,solids)

def place(name,x,y,z=0,angle=0,zone='',kind=None,**kw):
    assert name in models,name
    entry=dict(model=name,at=point(x,y,z),yaw=round(angle,4),**kw)
    if zone:entry['zone']=zone
    if zone and name in controls:entry['control']=controls[name]
    layout[kind or section].append(entry)
    return entry

def lamp(zone,x,y,z,power=1,radius=4.2,color='ffdbac',shadow=False,spot=0,yaw=0,pitch=-90):
    layout['lights'].append(dict(zone=zone,at=point(x,y,z),power=power,radius=radius,color=color,
                                 shadow=shadow,spot=spot,yaw=yaw,pitch=pitch))

def button(zone,x,y,z,angle=0):
    place('switch',x,y,z,angle,zone,'switches')

def mounted(target,name,x=0,y=0,z=0,angle=0,zone=''):
    """Place a separate scene relative to a support without nesting colliders."""
    a=math.radians(target['yaw'])
    u,h,v=target['at']
    return place(name,u+x*math.cos(a)-y*math.sin(a),-v+x*math.sin(a)+y*math.cos(a),
                 h+z,target['yaw']+angle,zone)

def save():
    write(ASSETS/'layout.json',json.dumps(dict(layout,models=models),indent=2,ensure_ascii=False))
    write(ASSETS/'materials.json',json.dumps(materials,indent=2,sort_keys=True))
    print('ASSETS:',len(models),'INSTANCES:',sum(map(len,layout.values())),
          'TRIANGLES REBUILT:',sum(t[1] for t in stats.values()))
