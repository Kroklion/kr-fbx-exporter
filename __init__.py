import sys

if "bpy" in locals():
    # clear submodules for reload
    if __name__ in sys.modules:
        del sys.modules[__name__]

    d_name = __name__ + "."
    for name in tuple(sys.modules):
        if name.startswith(d_name):
            del sys.modules[name]

import bpy
from . import io_scene_fbx


def register():
    io_scene_fbx.register()
    pass
    
def unregister():
    io_scene_fbx.unregister()
