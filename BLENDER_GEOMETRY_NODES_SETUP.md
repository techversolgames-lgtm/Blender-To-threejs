# How to Connect Custom Properties to Geometry Nodes

## The Problem

Custom properties are being set, but geometry nodes aren't reading them. This is because **geometry nodes don't automatically read custom properties** - you need to connect them!

## Solution: Use Object Info Node

In your Blender geometry nodes setup, you need to read the custom properties using an **Object Info** node or **Input > Object** node.

### Method 1: Using Object Info Node (Recommended)

1. In your Geometry Nodes editor, add an **Object Info** node
2. The Object Info node can access:
   - Location, Rotation, Scale
   - But **NOT** custom properties directly

### Method 2: Using Input > Object Node (Better for Custom Properties)

1. In Geometry Nodes, add **Input > Object** node
2. This node can read custom properties from the object
3. Connect it to your Group Input nodes

### Method 3: Connect Custom Properties to Group Inputs (Best)

1. In your Geometry Nodes modifier:
   - Go to the modifier properties
   - You should see your Group Input parameters
   - These should be connected to your custom properties

2. **In Blender Python** (run this in Blender's console or as a script):
```python
import bpy

obj = bpy.context.active_object

# Get geometry nodes modifier
for mod in obj.modifiers:
    if mod.type == 'NODES':
        # Access the node group
        node_group = mod.node_group
        
        # Find Group Input node
        for node in node_group.nodes:
            if node.type == 'GROUP_INPUT':
                # Check inputs
                for input in node.outputs:
                    print(f"Input: {input.name}")
                    
                # You can set default values here if needed
                break
```

### Method 4: Use Driver (Alternative)

Instead of custom properties, you could use Blender's driver system, but custom properties are easier for Three.js.

## Quick Fix: Verify Your Setup

1. **In Blender**, select your object
2. **Check Geometry Nodes Modifier**:
   - Is it enabled? (eye icon should be on)
   - Does it have a node group?
   - Are the Group Inputs connected to your geometry?

3. **Check Custom Properties**:
   - Object Properties > Custom Properties
   - Do you see Width, Height, Depth, etc.?
   - Are the values changing when you modify them?

4. **Test in Blender**:
   - Change a custom property value
   - Does the geometry update?
   - If NO → Your geometry nodes aren't connected to custom properties
   - If YES → The issue is in the export/regeneration process

## How Geometry Nodes Should Read Custom Properties

Your geometry nodes setup should have:

```
Group Input (Width, Height, Depth, etc.)
    ↓
[Your Geometry Node Logic]
    ↓
Group Output (Geometry)
```

The Group Input values should be **driven by** or **linked to** the object's custom properties.

## Debugging in Blender

Run this in Blender's Python console to check connections:

```python
import bpy

obj = bpy.context.active_object
print("Custom properties:", list(obj.keys()))

for mod in obj.modifiers:
    if mod.type == 'NODES':
        print(f"\nModifier: {mod.name}")
        print(f"Node group: {mod.node_group.name if mod.node_group else 'None'}")
        
        if mod.node_group:
            for node in mod.node_group.nodes:
                if node.type == 'GROUP_INPUT':
                    print(f"\nGroup Input node outputs:")
                    for output in node.outputs:
                        print(f"  - {output.name}: {output.default_value}")
```

## Next Steps

1. **Verify in Blender** that changing custom properties updates the geometry
2. If it works in Blender but not in the server → Check the server script
3. If it doesn't work in Blender → Fix your geometry nodes setup first




