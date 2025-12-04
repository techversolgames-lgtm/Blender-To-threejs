"""
Blender Python Script to Export Geometry Node Parameters
⚠️ IMPORTANT: This script MUST be run INSIDE Blender, not from command line!

Instructions:
1. Open Blender
2. Go to Scripting workspace (top menu bar)
3. Click "New" to create a new text file
4. Paste this entire script into the text editor
5. Select your object with geometry nodes (in 3D Viewport)
6. Run the script:
   - Press Alt+P, OR
   - Click "Run Script" button, OR
   - Click Script > Run Script
7. Check the console/terminal for confirmation messages
8. Export to GLB with "Include > Custom Properties" enabled

DO NOT run this with: python blender_export_script.py
It will fail because 'bpy' module only exists inside Blender!
"""

try:
    import bpy
except ImportError:
    print("=" * 60)
    print("ERROR: This script must be run INSIDE Blender!")
    print("=" * 60)
    print()
    print("The 'bpy' module is only available when running Python")
    print("inside Blender, not from regular Python.")
    print()
    print("To use this script:")
    print("1. Open Blender")
    print("2. Go to Scripting workspace")
    print("3. Paste this script into the text editor")
    print("4. Select your object")
    print("5. Run the script (Alt+P)")
    print()
    exit(1)

# Get the active object (your object with geometry nodes)
obj = bpy.context.active_object

if obj is None:
    print("Error: No object selected. Please select your object with geometry nodes.")
else:
    print(f"Adding custom properties to: {obj.name}")
    
    # Clear existing custom properties (optional - comment out if you want to keep them)
    # obj.keys() returns all custom property keys
    # for key in list(obj.keys()):
    #     del obj[key]
    
    # Add dimension parameters (Width, Height, Depth)
    # These should match your Group Input nodes
    obj["Width"] = 2.0
    obj["Height"] = 2.0
    obj["Depth"] = 2.0
    
    # Add position parameters (X, Y, Z)
    obj["X"] = 0.0
    obj["Y"] = 0.0
    obj["Z"] = 0.0
    
    # Add integer parameter
    obj["Integer"] = 0
    
    # Add boolean parameter
    obj["Boolean"] = False
    
    # Add menu/enum parameter
    # Note: Blender doesn't directly export enums, so we'll use an integer
    # 0 = Box, 1 = Grid, 2 = Cone
    # You'll need to map this in your geometry nodes
    obj["Menu"] = 0  # 0=Box, 1=Grid, 2=Cone
    
    # Alternative: Store menu as string (if your setup supports it)
    # obj["Menu"] = "Box"
    
    print("Custom properties added:")
    print(f"  Width: {obj['Width']}")
    print(f"  Height: {obj['Height']}")
    print(f"  Depth: {obj['Depth']}")
    print(f"  X: {obj['X']}")
    print(f"  Y: {obj['Y']}")
    print(f"  Z: {obj['Z']}")
    print(f"  Integer: {obj['Integer']}")
    print(f"  Boolean: {obj['Boolean']}")
    print(f"  Menu: {obj['Menu']}")
    print("\nNow export to GLB with 'Include > Custom Properties' enabled!")


