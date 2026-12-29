"""Blender 4.5 LTS command line entry point. See README for usage."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bpy
import kit
import surfaces

args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
kit.selection.update(s for s in args if not s.startswith('--'))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
if '--models-only' not in args and not kit.selection:
    surfaces.build()
if '--surfaces-only' not in args:
    import study, common, shell, ground, upper, landscape
    common.build()
    study.build()
    shell.build()
    ground.build()
    upper.build()
    landscape.build()
    kit.save()
    import winter
    winter.build(kit.layout['garden'])
    import floorplan
    floorplan.draw()
