# Blender Export Guide for Geometry Nodes

This guide explains how to export your Blender geometry nodes setup so that parameters can be controlled in Three.js.

## Method 1: Custom Properties (Easiest)

### Step 1: Add Custom Properties in Blender

1. Select your object with geometry nodes
2. Go to **Object Properties** (orange cube icon) > **Custom Properties**
3. Click the **+** button to add a new property
4. Name it (e.g., `displacement`, `scale`, `wave_amplitude`)
5. Set the type (usually **Float** or **Int**)
6. Set the default value

### Step 2: Connect to Geometry Nodes

1. In your Geometry Nodes editor, add an **Object Info** node
2. Use the **Object Info** node's **Location**, **Rotation**, or **Scale** outputs
3. Or use **Input > Object** to access custom properties
4. Connect these to your geometry node inputs

### Step 3: Export to GLB

1. File > Export > glTF 2.0 (.glb/.gltf)
2. In export settings:
   - Enable **Include > Custom Properties**
   - Choose your export format (GLB recommended)
3. Export

The custom properties will be available in Three.js as `object.userData.propertyName`.

## Method 2: Using Geometry Node Group Inputs

### Step 1: Create Geometry Node Group

1. Add a **Geometry Nodes Modifier** to your object
2. Create a new geometry node group
3. Add **Group Input** node
4. Expose parameters you want to control:
   - Right-click on a value input
   - Select **"Add to Group Input"**
   - Name it appropriately

### Step 2: Link to Custom Properties

1. In the modifier, you can link group inputs to custom properties
2. Or use **Object Info** node to read custom properties

### Step 3: Export

Same as Method 1 - export with custom properties enabled.

## Method 3: Using Extras (Advanced)

For more complex data structures:

1. Use Python script in Blender to add data to `extras`:
```python
import bpy

# Add custom data to object
obj = bpy.context.active_object
obj['geometryNodeParams'] = {
    'displacement': 0.5,
    'scale': 1.0,
    'wave_amplitude': 0.2
}
```

2. Export as GLB - this data will be in `gltf.extras`

## Method 4: Multiple Baked Versions

For parameters that significantly change geometry:

1. Create multiple versions of your model with different parameter values
2. Export each as a separate GLB
3. In Three.js, swap between models based on parameter values
4. Or use morph targets/shape keys for smooth transitions

## Method 5: Export Parameter Metadata

Create a separate JSON file with parameter definitions:

```json
{
  "parameters": {
    "displacement": {
      "type": "float",
      "min": 0,
      "max": 2,
      "default": 0.5,
      "step": 0.01
    },
    "scale": {
      "type": "float",
      "min": 0.1,
      "max": 3,
      "default": 1.0,
      "step": 0.1
    }
  }
}
```

Load this alongside your GLB in Three.js.

## Recommended Workflow

1. **Design in Blender**: Create your geometry nodes setup
2. **Expose Parameters**: Use custom properties for values you want to control
3. **Test Export**: Export and verify custom properties are included
4. **Implement in Three.js**: Use the viewer to load and test
5. **Add Shader Modifications**: For real-time changes, use the advanced example with shaders

## Example Blender Setup

```
Object
├── Custom Properties
│   ├── displacement: 0.5
│   ├── scale: 1.0
│   └── wave_amplitude: 0.2
└── Geometry Nodes Modifier
    └── Group Input
        ├── Displacement (linked to custom property)
        ├── Scale (linked to custom property)
        └── Wave Amplitude (linked to custom property)
```

## Testing Your Export

1. Load your GLB in the Three.js viewer
2. Check the browser console for logged parameters
3. Verify that controls appear for your custom properties
4. Test parameter modification

## Limitations

- **Geometry nodes cannot run in Three.js**: The actual node graph executes only in Blender
- **Real-time modification**: Requires implementing the logic in Three.js (shaders, compute shaders, or JavaScript)
- **Complex operations**: May need to bake multiple versions or use advanced techniques

## Next Steps

For real-time geometry modification, see `advanced-example.js` which shows how to:
- Use shaders for vertex displacement
- Modify geometry attributes directly
- Create parameterized materials





