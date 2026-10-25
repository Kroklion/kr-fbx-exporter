# AI generated

import bpy
import numpy as np

def _copy_shape_key_properties(source, target):
    """Copy the shape-key properties relevant to export."""
    for attr in (
        "value",
        "slider_min",
        "slider_max",
        "mute",
        "interpolation",
        "vertex_group",
        "lock_shape",
        "type",
    ):
        if not hasattr(source, attr):
            continue

        try:
            setattr(target, attr, getattr(source, attr))
        except (AttributeError, TypeError, ValueError):
            # Some properties may not be writable in every Blender version.
            pass


def mesh_with_shape_keys_applied(ob, depsgraph, shape_key_mapping):
    """
    Return an evaluated mesh with reconstructed relative shape keys.

    The original object, its mesh data, and its modifier stack are not modified.

    Raises RuntimeError if a shape key produces a different vertex count
    from the evaluated basis mesh.
    """
    source_mesh = ob.data
    source_keys = source_mesh.shape_keys

    if source_keys is None or len(source_keys.key_blocks) < 2:
        raise ValueError(
            f"{ob.name!r} has no shape keys to reconstruct"
        )

    if not source_keys.use_relative:
        raise ValueError(
            f"{ob.name!r} uses absolute shape keys; this helper supports relative shape keys only"
        )

    source_blocks = list(source_keys.key_blocks)
    
    # Temporary objects and copies must be removed on both success and failure.
    output_mesh = None
    basis_obj = None
    basis_mesh = None
    success = False

    # Link temporary objects into the current scene so the dependency graph
    # can evaluate their modifiers.
    collection = bpy.context.scene.collection

    def make_temp_object():
        """Create an independent object and mesh-data copy."""
        temp_obj = ob.copy()

        temp_mesh = source_mesh.copy()
        temp_obj.data = temp_mesh

        collection.objects.link(temp_obj)
        return temp_obj

    def evaluate_mesh(temp_obj):
        """Extract the evaluated geometry as an independent mesh."""
        depsgraph.update()

        evaluated_obj = temp_obj.evaluated_get(depsgraph)

        return bpy.data.meshes.new_from_object(
            evaluated_obj,
            preserve_all_data_layers=True,
            depsgraph=depsgraph,
        )
    
    try:
        # -------------------------------------------------------------
        # 1. Evaluate the basis with all shape keys removed.
        # -------------------------------------------------------------
        basis_obj = make_temp_object()

        # Remove the keys from the copied mesh, not the original.
        for key_block in reversed(
            list(basis_obj.data.shape_keys.key_blocks)
        ):
            basis_obj.shape_key_remove(key_block)

        # This evaluated mesh becomes the basis of the exported mesh.
        output_mesh = evaluate_mesh(basis_obj)
        
        # Reuse basis_obj to host the reconstructed shape keys.
        # Replace its copied source mesh with the evaluated output mesh.
        basis_mesh = basis_obj.data
        basis_obj.data = output_mesh

        basis_source = source_blocks[0]
        basis_target = basis_obj.shape_key_add(
            name=basis_source.name,
            from_mix=False,
        )
        _copy_shape_key_properties(basis_source, basis_target)

        target_blocks = {basis_source.name: basis_target}

        # -------------------------------------------------------------
        # 2. Evaluate each shape key independently.
        # -------------------------------------------------------------
        for index, source_key in enumerate(source_blocks[1:], start=1):
            temp_obj = make_temp_object()
            temp_obj.name = f"{ob.name}_FBXShape_{source_key.name}"

            # Evaluate only this shape key through the modifier stack.
            temp_obj.show_only_shape_key = True
            temp_obj.active_shape_key_index = index

            evaluated_mesh = evaluate_mesh(temp_obj)

            try:
                basis_count = len(output_mesh.vertices)
                shape_count = len(evaluated_mesh.vertices)

                if shape_count != basis_count:
                    raise RuntimeError(
                        f"Cannot export shape keys for {ob.name!r}: "
                        f"shape key {source_key.name!r} produced "
                        f"{shape_count} vertices, but the evaluated "
                        f"basis has {basis_count}. "
                        "The modifier stack changes topology "
                        "incompatibly across shape keys."
                    )

                target_key = basis_obj.shape_key_add(
                    name=source_key.name,
                    from_mix=False,
                )

                _copy_shape_key_properties(source_key, target_key)

                # Transfer the evaluated positions. The evaluated mesh
                # supplies absolute vertex coordinates, not shape deltas.
                coordinates = np.empty(
                    shape_count * 3,
                    dtype=np.float32,
                )
                evaluated_mesh.vertices.foreach_get("co", coordinates)
                target_key.data.foreach_set("co", coordinates)

                target_blocks[source_key.name] = target_key

            finally:
                # This mesh was created only to extract the shape positions.
                bpy.data.meshes.remove(evaluated_mesh)
                
                temp_mesh = temp_obj.data
                bpy.data.objects.remove(temp_obj, do_unlink=True)
                bpy.data.meshes.remove(temp_mesh)

        # -------------------------------------------------------------
        # 3. Reconnect relative-key relationships.
        # -------------------------------------------------------------
        for source_key in source_blocks:
            target_key = target_blocks[source_key.name]
            target_key.relative_key = target_blocks[
                source_key.relative_key.name
            ]

        shape_key_mapping[output_mesh.as_pointer()] = {
            key.name: key
            for key in source_blocks
        }

        success = True
        return output_mesh

    finally:
        if basis_obj is not None:
            if basis_obj.name in bpy.data.objects:
                bpy.data.objects.remove(basis_obj, do_unlink=True)

        if basis_mesh is not None and basis_mesh.users == 0:
            bpy.data.meshes.remove(basis_mesh)

        # On failure, remove the incomplete output mesh as well.
        if (
            not success
            and output_mesh is not None
            and output_mesh.users == 0
        ):
            bpy.data.meshes.remove(output_mesh)
