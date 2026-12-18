# FBX Exporter with Fixes and Extensions

A fork of Blenders FBX exporter.

## Features

**Fixes for "Apply Transform" Problems**
   - Object transforms break on every second relation
   - Armature orientation not baked


**Fix for Unit settings**
   - Scale of armature is 100, first bone 0.01 with FBX exporter default scale setting. Units can now be left at default in both Blender and Unity while **"Apply Transform"** is active.

**Choose Bones By Group**
   - A new setting "Bone Group" is added: Name of a bone group. If not empty, export only bones contained in this group and their parents. Will be unavailable if 'Only Deform Bones' is set

**Omit Armature Node**
   - The "Armature FBXNode Type" drop down gets an additional option 'OMIT'. The armature node is discarded and root bones are put into FBX root. Allows root motion to work in Unity.

**Apply Modifiers with Shape Keys**
   - Uses the workaround also found in other extensions: Evaluate the resulting mesh and reconstruct shape keys from that by vertex index. The limitations still apply: The modifiers may not change the topology (vertex count/ordering) depending on the shape, like i.e. the
   "remesh" modifier or a "merge by distance" in a Geometry Nodes setup may do.
   - Shape keys will not disappear in the export anymore if the modifiers meet these requirements.

**Use Action Slots for Animation Export**
   - "Use Action Slots" is a new exporter setting. When checked, it overrides the "All Actions" choice and exports Blender actions 1:1 as Takes, each animating all targets of the action's slots (instead of creating a separate Take per animated object, as "All Actions" does). Slots are matched to their targets by Slot Display Name: first against the name of the animated data (e.g. mesh, camera, light, shape keys, material), then against object names as a fallback.

   - If "Export Flag" is set, only actions that have a boolean custom property of that name set to True are exported. Actions where the property is missing or not a boolean are skipped. If left empty, every action for which a mapping can be established is exported.

   - Slots that cannot be matched are skipped with a warning in the console.

   - A rudimentary Action Manager (Action Slot Assigner) is available as part of [k-blender-tools](https://github.com/Kroklion/k-blender-tools).

---

## Installation
1. **Download:**  
   Download the repository as a ZIP file (Code → Download ZIP).

2. **Install the Add-on:**  
   In Blender, navigate to:
   - **Edit > Preferences > Add-ons > Add-Ons Settings** (click the dropdown symbol)
   - Select **Install from Disk** and point to the downloaded ZIP file.

## Usage

**kr FBX (.fbx)** appears under File > Export. Use like the official FBX exporter.


## Requirements

* Blender 5.2 minimum version for now.

---

## License

This project is licensed under the terms of the [GNU General Public License v2.0](LICENSE).

---

## Acknowledgements

* This project forks Blender's [io_scene_fbx](https://projects.blender.org/blender/blender/src/branch/main/scripts/addons_core/io_scene_fbx) core addon, specifically the Python FBX exporter.
* Thanks to [A-Ribeiro](https://github.com/A-Ribeiro/CustomBlenderFBXExporter) for the initial analysis of the Unity Root Motion problem.