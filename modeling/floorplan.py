"""Regenerate the floor guide from the game's metre-space layout."""
from config import ROOT, ASSETS, STAIRS
from pathlib import Path
import json,math,re

INK="#203d39"
OAK="#b68b5c"
WALL="#2c4641"
WINDOW="#87c4c3"
CLOTH="#b2bda2"
PAPER="#faf8f0"

def draw():
    plan=json.loads((ASSETS/'layout.json').read_text('utf-8'))
    output=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1512 836" width="1512" height="836">',
        '<title>MyHome 一、二层导览</title>',
        '<style>text{font-family:"Microsoft YaHei", "Noto Sans CJK SC",sans-serif;fill:#203d39}</style>',
        '<rect width="1512" height="836" fill="#faf8f0"/>']
    add=output.append
    scale=47
    def rect(x,y,w,h,fill,r=.0,stroke="none",sw=.024):
        add(f'<rect x="{x-w/2:.3f}" y="{y-h/2:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def text(x,y,t,size,bold=False,anchor="middle"):
        add(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{anchor}" font-size="{size}" font-weight="{650 if bold else 400}">{t}</text>')
    text(49,57,'MyHome',33,True,'start')
    text(215,56,'住宅平面导览',22,False,'start')
    text(1458,55,'北 ↑',21,True,'end')
    add('<circle cx="1114" cy="48" r="6" fill="#c86c32"/>')
    text(1130,55,'灯光开关',18,False,'start')
    add('<path d="M1245 48 h35" stroke="#87c4c3" stroke-width="6"/>')
    text(1291,55,'玻璃',18,False,'start')
    add('<path d="M49 81 H1463" stroke="#c9cec2" stroke-width="2"/>')
    for f,cx in [(0,394),(1,1118)]:
        cy=481
        text(cx-328,131,['01   一楼','02   二楼'][f],24,True,'start')
        add(f'<g transform="translate({cx} {cy}) scale({scale})">')
        rect(0,0,14,10.8,'#eee4cf')
        if f:
            rect(2.978,-6.521,7.998,2.247,'#e4cfab',.02,WINDOW,.072)
            rect(2.9,1.071,1.76,4.83,'#fffdfa')
            rect(.334,3.664,2.991,3.223,'#dfede8')
            rect(-3.974,-3.218,5.78,4.02,'#e4e9d6')
            rect(5.423,1.79,2.96,6.986,'#e4e5e1')
        else:
            rect(5.417,3.418,3.04,3.72,'#dfede8')
            rect(.171,6.1,3.333,1.39,'#e9e5d9')
            rect(.171,6.861,1.658,.147,'#d6d4c9')
        for record in plan['building']:
            name=record['model']
            x,h,y=record['at']
            if name in ['balcony','canopy','flat_roof','gallery_slab','foundation','suite_floor','wash_floor','oak_stairs'] or abs(h-f*3.2)>.1:continue
            add(f'<g transform="translate({x} {y}) rotate({-record["yaw"]})">')
            scene=(ROOT/plan['models'][name][6:]).read_text('utf8')
            shapes=re.findall(r'size = Vector3\(([^)]+)\)',scene)
            points=re.findall(r'Collision_\d+"[^\n]+\nposition = Vector3\(([^)]+)\)',scene)
            solid_points=set(re.findall(r'Opaque_\d+"[^\n]+\nposition = Vector3\(([^)]+)\)',scene))
            for d,p in zip(shapes,points):
                w,height,t=map(float,d.split(','))
                xx,b,z=map(float,p.split(','))
                if b-height/2>1.4:continue
                is_glass=abs(t-.20)<.001 and p not in solid_points
                rect(xx,z,w,t,WINDOW if is_glass else WALL)
                if is_glass:rect(xx,z,w-.056,.056,PAPER)
            add('</g>')
        for entry in plan['doors']:
            x,h,y=entry['at'];w=entry['width']
            if abs(h-f*3.2)>.1:continue
            add(f'<g transform="translate({x} {y}) rotate({-entry["yaw"]}) scale(1 {-entry["swing"]})">')
            add(f'<path d="M{w} 0 A{w} {w} 0 0 1 0 {w}" stroke="#aa8e68" stroke-width=".024" stroke-dasharray=".06 .04" fill="none"/>')
            rect(0,w/2,.071,w,OAK)
            add('</g>')
        for p in plan['furniture']:
            x,h,y=p['at'];name=p['model']
            if abs(h-f*3.2)>.16:continue
            add(f'<g transform="translate({x} {y}) rotate({-p["yaw"]})">')
            if name in ['fern','olive','rubber_tree','dracaena']:
                for i in range(6):
                    add(f'<ellipse cx="0" cy=".172" rx=".114" ry=".219" fill="#739275" transform="rotate({i*60})"/>')
            elif name in ['wool_carpet','small_rug','woven_rug','indigo_rug','entry_mat','poster_2','poster_1','poster_0','floor_mirror','lamp']:pass
            else:
                scene=(ROOT/plan['models'][name][6:]).read_text('utf8')
                dims=re.findall(r'size = Vector3\(([^)]+)\)',scene)
                pos=re.findall(r'position = Vector3\(([^)]+)\)',scene)
                for d,pt in zip(dims,pos):
                    w,height,t=map(float,d.split(','))
                    a,b,c=map(float,pt.split(','))
                    if b-height/2>1.0 or min(w,t)<.072:continue
                    color=CLOTH if name in ['linen_sectional','wicker','task_chair','gaming_chair','dining_chair','beanbag','stool','platform_bed'] else '#c69c70'
                    if name in ['wc','vanity','rain_shower','fridge','travertine_table','island']:color='#fffdf8'
                    r=.26 if name in ['wc','wicker','beanbag','dining_chair','stool','task_chair','side_table','travertine_table'] else .048
                    rect(a,c,w,t,color,r,'#a39779')
                if name=='rain_shower':rect(0,0,1.266,1.33,'#b4d6d4',.08,WINDOW)
            add('</g>')
        stairs=STAIRS
        for j in range(stairs["steps"]-1):
            rect(2.9,-stairs['start']-(j+.5)*stairs['tread'],1.674,stairs['tread']-.018,'#ceac7d')
        rot=180 if f else 0
        add(f'<path transform="rotate({rot} 2.9 1.06)" d="M2.9 2.98 V-.863 m-.157 .266 l.157 -.266 l.157 .266" fill="none" stroke="#42554b" stroke-width=".053"/>')
        for p in plan['switches']:
            x,h,y=p['at']
            if abs(h-1.25-f*3.2)>.32:continue
            a=math.radians(p['yaw'])
            add(f'<circle cx="{x+.136*math.sin(a):.3f}" cy="{y+.136*math.cos(a):.3f}" r=".104" fill="#c86c32" stroke="#fffaf0" stroke-width=".036"/>')
        add('</g>')
        labels=([(-.386,-2.941,'玄关'),(-4.312,-.486,'客厅'),(-3.558,1.452,'餐厅'),(4.977,2.729,'厨房'),(5.365,-2.892,'卫生间'),(2.907,-1.168,'上楼')] if not f else
                [(-3.627,2.889,'书房'),(-3.223,-2.412,'主卧'),(.099,-2.871,'主卫'),(5.382,.165,'娱乐室'),
                 (2.148,3.614,'楼梯厅'),(2.257,6.944,'阳台'),(2.906,-1.106,'下楼')])
        for x,y,name in labels:
            tx,ty=cx+x*scale,cy-y*scale
            w=18*len(name)+20
            add(f'<rect x="{tx-w/2:.1f}" y="{ty-16:.1f}" width="{w}" height="32" rx="8" fill="#fffdf7" opacity=".94"/>')
            text(tx,ty+6.5,name,17,True)
    add('<path d="M62 788 H109 M156 788 H203" stroke="#203d39" stroke-width="8"/>')
    add('<path d="M109 788 H156" stroke="#b68b5c" stroke-width="8"/>')
    text(222,795,'3 m',17,False,'start')
    text(1459,795,'每层外轮廓 14.0 × 10.8 m     /     层高 3.2 m',18,False,'end')
    add('</svg>')
    dest=ROOT/'docs'/'plan.svg'
    dest.parent.mkdir(exist_ok=True)
    dest.write_text('\n'.join(output)+'\n',encoding='utf8',newline='\n')

if __name__=='__main__':draw()
