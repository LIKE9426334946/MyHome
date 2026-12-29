"""房屋几何参数。建模使用右手系，X 向东、Y 向北、Z 向上，米。"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
WIDTH, DEPTH = 14.0, 10.8
OUTER, INNER = .20, .14
LEVEL, SLAB = 3.20, .20
CEILING = LEVEL - SLAB
WEST, EAST = -WIDTH/2 + OUTER, WIDTH/2 - OUTER
SOUTH, NORTH = -DEPTH/2 + OUTER, DEPTH/2 - OUTER
DOOR_H = 2.32
STAIRS = dict(left=2.02, right=3.78, start=-3.46, rise=LEVEL,
              steps=18, tread=.28)
STAIRS["end"] = STAIRS["start"] + (STAIRS["steps"]-1)*STAIRS["tread"]
# 隔墙中心线
BATH_X, BATH_Y = 3.92, -1.60
MASTER_X, MASTER_Y = -1.12, 1.16
ENSUITE_Y, ENSUITE_X = -2.04, 1.82
GAME_X, GAME_Y = 3.92, 1.66
SEED=7319
TEXEL=1024

# 露天区域与积雪共用的尺寸。矩形依次为 X 最小值、最大值、Y 最小值、最大值。
ROOF = (-7.45, 7.45, -5.82, 5.83)
BALCONY = (-1.02, 6.985, 5.4, 7.627)
PORCH_CENTER = (.181, -6.20, 2.814)
PORCH_SIZE = (3.324, 1.774, .169)
PAVERS = [(.167, -6.38-i*.764, -.087) for i in range(10)]
PAVER_SIZE = (1.546, .702, .094)
LAWN_Z = -.107
BOLLARDS = [(x, y) for x in (-1.41, 1.791) for y in (-6.682, -8.387, -10.79)]
SNOW_FIELD = 32.0
SNOW_DEPTH = .12
