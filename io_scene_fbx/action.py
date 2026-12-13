import bpy

# AI generated

T = bpy.types

# target_id_type -> (bpy.data collection holding the target itself,
#                    bpy.data collection of its owner (None if there is no owner),
#                    expected type of owner.data,
#                    attribute path from the owner to the target)
_SLOT_TARGETS = {
    "OBJECT":   ("objects",     None,        None,       ()),
    "ARMATURE": ("armatures",   "objects",   T.Armature, ("data",)),
    "CAMERA":   ("cameras",     "objects",   T.Camera,   ("data",)),
    "CURVE":    ("curves",      "objects",   T.Curve,    ("data",)),
    "CURVES":   ("hair_curves", "objects",   T.Curves,   ("data",)),
    "LIGHT":    ("lights",      "objects",   T.Light,    ("data",)),
    "MESH":     ("meshes",      "objects",   T.Mesh,     ("data",)),
    "KEY":      ("shape_keys",  "objects",   T.Mesh,     ("data", "shape_keys")),
    "MATERIAL": ("materials",   None,        None,       ()),
    "NODETREE": ("node_groups", "materials", None,       ("node_tree",)),
}


def resolve_slot_id(slot):
    """Return the ID block an action slot targets, or None if unresolved.

    Slot names usually equal the target's own name. Some targets (e.g. shape
    keys named "Key.001") are easier to identify by their owner's name, so
    the owner is used as a fallback.
    """
    name = getattr(slot, "name_display", "")
    entry = _SLOT_TARGETS.get(getattr(slot, "target_id_type", ""))
    if entry is None or not name:
        return None
    data_coll, owner_coll, data_type, path = entry

    block = getattr(bpy.data, data_coll).get(name)
    if block is not None:
        return block

    if owner_coll is None:
        return None
    block = getattr(bpy.data, owner_coll).get(name)
    if block is None or (data_type and not isinstance(block.data, data_type)):
        return None
    for attr in path:
        block = getattr(block, attr, None)
    return block


def object_uses_id(ob, id_block):
    """True if id_block is the object itself, its data, its shape keys or one of its materials/node trees."""
    # Compare with '==': bpy may create different wrappers for the same ID.
    data = ob.data
    if ob == id_block or (data is not None and data == id_block):
        return True
    if data is not None and getattr(data, "shape_keys", None) == id_block:
        return True
    for ms in ob.material_slots:
        mat = ms.material
        if mat is not None and (mat == id_block or mat.node_tree == id_block):
            return True
    return False
