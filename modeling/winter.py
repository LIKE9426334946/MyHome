"""Outdoor snow. Bake the metre-space deposition map once, not every frame.

The PNG channels are data, sampled linearly. Red is final depth / (2 * mean),
green is the paving height mask, blue is a local delay before snow takes hold.
The roof, porch and balcony footprints also clip falling flakes in world space.
"""
import json
import math
import numpy as np
import surfaces as tex
import geometry as geo
from kit import write, point
from config import (ASSETS, SEED, LEVEL, ROOF, BALCONY, PORCH_CENTER, PORCH_SIZE,
                    PAVERS, PAVER_SIZE, LAWN_Z, BOLLARDS, SNOW_FIELD, SNOW_DEPTH)


def rectangle(center, size):
    x, y, _ = center
    w, d, _ = size
    return x-w/2, x+w/2, y-d/2, y+d/2


def footprint(rect, top, margin=0):
    # Horizontal coordinates converted to Godot's X, Z, then the height.
    x0, x1, y0, y1 = rect
    return [round(v, 5) for v in (x0-margin, -y1-margin, x1+margin, -y0+margin, top)]


PORCH = rectangle(PORCH_CENTER, PORCH_SIZE)
PORCH_TOP = PORCH_CENTER[2]+PORCH_SIZE[2]/2
SHELTERS = [footprint(ROOF, 2*LEVEL+.057, .10),
            footprint(PORCH, PORCH_TOP), footprint(BALCONY, LEVEL)]


def smooth(a, b, x):
    t = np.clip((x-a)/(b-a), 0, 1)
    return t*t*(3-2*t)


def deposition(garden):
    tex.plane(1024)
    x = (tex.x-.5)*SNOW_FIELD + SNOW_FIELD/2048
    z = (tex.y-.5)*SNOW_FIELD + SNOW_FIELD/2048

    def distance(bounds):
        x0, z0, x1, z1, _ = bounds
        u, v = np.maximum(x0-x, x-x1), np.maximum(z0-z, z-z1)
        return np.hypot(np.maximum(u, 0), np.maximum(v, 0))+np.minimum(np.maximum(u, v), 0)

    # The variable edges break up the first dusting and soften the eaves.
    wind = tex.noise(12, 7)*.72 + tex.noise(24, 19)*.36 + tex.noise(56, 35)*.17
    powder = tex.fbm(58, 4)
    # A little windblown snow reaches under the eaves, but the threshold,
    # the porch and the sheltered patio below the balcony remain clear.
    cover = np.minimum.reduce([distance(SHELTERS[0])+.373,
                               distance(SHELTERS[1]), distance(SHELTERS[2])])
    exposed = smooth(-.055, .32, cover+.047*wind+.014*powder)
    banks = np.exp(-((cover-.59-.18*wind)/.41)**2)*.26
    banks += .43*smooth(12.11, 13.89, np.maximum(abs(x), abs(z))+.19*wind)
    for tree in garden:
        if not tree['model'].startswith('tree_'):
            continue
        a, _, b = tree['at']
        if max(abs(a), abs(b)) > SNOW_FIELD/2:
            continue
        radius = np.hypot(x-a, z-b)
        banks += .51*np.exp(-((radius-.27)/.51)**2)
    for a, b in BOLLARDS:
        banks += .19*np.exp(-np.square(np.hypot(x-a, z+b)/.27))

    stones = np.minimum.reduce([distance(footprint(rectangle(p, PAVER_SIZE), 0)) for p in PAVERS])
    path = distance(footprint((PAVERS[0][0]-PAVER_SIZE[0]/2, PAVERS[0][0]+PAVER_SIZE[0]/2,
                               PAVERS[-1][1]-PAVER_SIZE[1]/2, PAVERS[0][1]+PAVER_SIZE[1]/2), 0))
    banks += .31*np.exp(-((path-.22+.04*wind)/.22)**2)
    paving = 1-smooth(-.071, .017, stones)
    depth = np.clip(1 + .122*wind + .039*powder + banks, .64, 1.94)
    # A shallower wind-scoured strip along the stepping stones.
    depth *= 1-.28*(1-smooth(-.058, .172, path))
    delay = np.clip(.165-.064*wind+.058*powder+.095*paving, .007, .48)
    tex.png('winter_yard', np.stack((depth*exposed*.5, paving, delay), axis=2)*255)


def powder_map():
    tex.plane(512)
    coarse = tex.fbm(5, 5)
    grain = tex.grain()
    h = coarse*1.37 + tex.noise(65)*.19 + tex.noise(123)*.103 + grain*.086
    dx, dz = (np.roll(h, 1, k)-np.roll(h, -1, k) for k in (1, 0))
    tex.png('winter_powder', np.stack((128+dx*67, 128+dz*67, 128+coarse*32+grain*19), axis=2))


def cloud_layer():
    # Seamless longitude, soft layers of stratus with a pale horizon.
    tex.plane(1024, 512)
    cloud = tex.noise(8, 6)*.62 + tex.noise(15, 19)*.25 + tex.noise(34, 39)*.16
    cloud += tex.noise(64, 76)*.071 + tex.noise(128, 154)*.037
    cloud *= smooth(.015, .23, tex.y) * (1-smooth(.415, .505, tex.y))
    mask = 1-smooth(.453, .505, tex.y)
    shade = np.clip(cloud*34+tex.y*86+116, 83, 215)
    tex.png('winter_clouds', np.stack((shade, shade+12, shade+27, 144*mask), axis=2))


def sole():
    # Top of image is the toe. Transparent ridges leave fine grooves in the stamp.
    tex.plane(80, 160)
    u, v = (tex.x-.5)*2, (tex.y-.5)*2
    toe = ((abs(u+.044)/.642)**2.43+(abs(v+.347)/.516)**2.43)**(1/2.43)
    bridge = np.hypot((u-.085)/.432, (v-.086)/.456)
    heel = ((abs(u)/.519)**3+(abs(v-.536)/.337)**3)**(1/3)
    silhouette = np.minimum(np.minimum(toe, heel), bridge)
    tread = smooth(.43, .82, np.cos(49*v-7*abs(u)))
    pressure = (1-smooth(.83, 1.17, silhouette))*(.91-.24*tread)
    pressure *= 1-.66*np.exp(-np.square((v-.207)/.105))
    rgba = np.full((*u.shape, 4), 255, dtype='f')
    rgba[:, :, 3] = pressure*255
    tex.png('winter_sole', rgba)


def caps():
    # UV.x records height above the support so the rounded edges can rise
    # from each local surface together, despite all caps sharing one draw.
    geo.begin('winter_caps')

    def mound(x, y, base, w, d, height, radius=.064):
        n, m = max(1, math.ceil(w/.205)), max(1, math.ceil(d/.205))
        r = min(w*.498, d*.498, radius)
        phase = geo.rng.random()*8

        def coords(length, steps):
            half = length/2
            return ([-half, -half+.125*r, -half+.49*r] +
                    [-half+r+(length-2*r)*i/steps for i in range(steps+1)] +
                    [half-.49*r, half-.125*r, half])

        xs, ys = coords(w, n), coords(d, m)
        vertices, faces, uvs = [], [], []
        for j, b in enumerate(ys):
            for i, a in enumerate(xs):
                u = max(0, abs(a)-w/2+r)/r
                v = max(0, abs(b)-d/2+r)/r
                t = math.hypot(u, v)
                ax = a - math.copysign(r*u*(1-1/max(1, t)), a)
                by = b - math.copysign(r*v*(1-1/max(1, t)), b)
                h = height*(1+.092*math.sin(5*a+phase)*math.cos(4*b+phase)
                            +.037*math.cos(13*b-8*a+phase))
                h = (h+.005)*math.sqrt(max(0, 1-t*t))-.005
                vertices.append((x+ax, y+by, base+h))
                uvs.append((h, 0))
                if i and j:
                    k = len(vertices)-1
                    faces.append((k-len(xs)-1, k-len(xs), k, k-1))
        geo.mesh(vertices, faces, 'White', uvs)

    mound(0, 0, 2*LEVEL, ROOF[1]-ROOF[0]+.07, ROOF[3]-ROOF[2]+.06, .153, .13)
    mound(*PORCH_CENTER[:2], PORCH_TOP, PORCH_SIZE[0]+.052, PORCH_SIZE[1]+.04, .102, .077)
    for x, y in BOLLARDS:
        if -y > SHELTERS[1][3]:
            mound(x, y, .5045, .14, .14, .053)
    for angle in (0, 90, 180, 270):
        with geo.at(rot=angle):
            mound(0, 14.203, 1.5785, 28.568, .329, .123, .109)
            for i in range(8):
                mound(-12.439+i*3.548, 14.204, 1.829, .251, .351, .091, .097)
    x0, x1, y0, y1 = BALCONY
    y0 = max(y0, ROOF[3]+.1)
    mound((x0+x1)/2, y1-.06, LEVEL+1.146, x1-x0+.024, .104, .06)
    for x in (x0+.06, x1-.06):
        mound(x, (y0+y1-.096)/2, LEVEL+1.146, .099, y1-y0-.096, .061)
    geo.finish()


def build(garden):
    tex.rng = np.random.default_rng(SEED+931)
    deposition(garden)
    powder_map()
    sole()
    cloud_layer()
    caps()
    data = dict(span=SNOW_FIELD, ground=LAWN_Z, depth=SNOW_DEPTH,
                paver_rise=round(PAVERS[0][2]+PAVER_SIZE[2]/2-LAWN_Z, 5),
                shelters=SHELTERS,
                bollards=[point(x, y, .407) for x, y in BOLLARDS],
                porch_lights=[point(x, -5.60, 1.72) for x in (-.824, 1.171)])
    write(ASSETS/'weather.json', json.dumps(data, indent=2))
