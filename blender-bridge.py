"""
Blender Bridge Script
This script runs in Blender to regenerate geometry based on parameters from Three.js

Usage:
1. Save this script in your Blender file or as a separate file
2. Run Blender in background mode: blender --background --python blender-bridge.py
3. Or use it with the Blender Python API server
"""

import bpy
import json
import sys
import os

def update_geometry_from_params(params):
    """
    Update Blender object geometry based on parameters from Three.js
    
    Args:
        params: Dictionary with parameter values
            Example: {
                'Width': 3.0,
                'Height': 2.0,
                'Depth': 1.0,
                'X': 0.0,
                'Y': 0.0,
                'Z': 0.0,
                'Integer': 5,
                'Boolean': True,
                'Menu': 0
            }
    """
    # Get the active object (your object with geometry nodes)
    obj = bpy.context.active_object
    
    if obj is None:
        print("Error: No active object")
        return False
    
    # Update custom properties (these drive the geometry nodes)
    for key, value in params.items():
        if key in obj:
            obj[key] = value
            print(f"Updated {key} = {value}")
    
    # Force geometry nodes to update
    # This is important - geometry nodes need to recalculate
    bpy.context.view_layer.update()
    
    # Update dependency graph to ensure geometry nodes execute
    depsgraph = bpy.context.evaluated_depsgraph_get()
    obj_eval = obj.evaluated_get(depsgraph)
    
    print("Geometry updated successfully")
    return True

def export_geometry(output_path):
    """
    Export the updated geometry to GLB
    
    Args:
        output_path: Path where to save the GLB file
    """
    # Select the object
    obj = bpy.context.active_object
    if obj is None:
        print("Error: No active object to export")
        return False
    
    # Ensure object is selected
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    
    # Export to GLB
    bpy.ops.export_scene.gltf(
        filepath=output_path,
        use_selection=True,
        export_format='GLB',
        export_custom_properties=True,
        export_materials='EXPORT'
    )
    
    print(f"Exported to {output_path}")
    return True

def process_parameter_update(params_json, output_path):
    """
    Main function to process parameter update from Three.js
    
    Args:
        params_json: JSON string with parameters
        output_path: Where to save the updated GLB
    """
    try:
        params = json.loads(params_json)
        update_geometry_from_params(params)
        export_geometry(output_path)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

# Command line interface
if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: blender --background --python blender-bridge.py <params_json> <output_path>")
        sys.exit(1)
    
    params_json = sys.argv[1]
    output_path = sys.argv[2]
    
    # Load your Blender file first (if not already loaded)
    # bpy.ops.wm.open_mainfile(filepath="your_file.blend")
    
    success = process_parameter_update(params_json, output_path)
    sys.exit(0 if success else 1)




