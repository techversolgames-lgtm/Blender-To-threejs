# How We're Using Blender Geometry Nodes in Three.js

## ⚠️ Important Understanding

**Blender Geometry Nodes DO NOT run in Three.js.** They are Blender-specific and execute only in Blender. Here's how we're actually using them:

## The Workflow

### 1. **In Blender (Design Phase)**

```
Blender Geometry Nodes Setup:
┌─────────────────────────────────────┐
│  Group Input Nodes                   │
│  ├─ Width (Float)                   │
│  ├─ Height (Float)                  │
│  ├─ Depth (Float)                   │
│  ├─ X, Y, Z (Position)             │
│  ├─ Integer                         │
│  ├─ Boolean                         │
│  └─ Menu (Enum: Box/Grid/Cone)      │
│         ↓                            │
│  Geometry Node Graph                 │
│  (Processes parameters)              │
│         ↓                            │
│  Final Geometry (Baked)              │
└─────────────────────────────────────┘
```

**What happens:**
- You create geometry nodes with exposed parameters (Group Inputs)
- Blender **bakes** the geometry based on current parameter values
- The geometry is exported as a static mesh in the GLB file
- Custom properties are exported as metadata

### 2. **Export from Blender**

When you export to GLB:
- ✅ The **final geometry** (baked with current parameter values) is exported
- ✅ **Custom properties** (parameter names/values) are exported as metadata
- ❌ The **geometry node graph** is NOT exported (it's Blender-specific)
- ❌ The **node logic** is NOT exported

### 3. **In Three.js (Runtime)**

```
Three.js Viewer:
┌─────────────────────────────────────┐
│  Load GLB File                      │
│         ↓                           │
│  Extract Custom Properties          │
│  (Width, Height, Depth, etc.)       │
│         ↓                           │
│  Create UI Controls                 │
│  (Sliders, checkboxes, dropdowns)    │
│         ↓                           │
│  User Adjusts Parameters            │
│         ↓                           │
│  Update userData + Simple Transforms│
│  (Scale, position - NOT geometry)    │
└─────────────────────────────────────┘
```

## What Actually Happens

### ✅ What We CAN Do:

1. **Read Parameters**: Extract custom properties from the GLB file
   ```javascript
   // In main.js - extractGeometryNodeParams()
   // Reads: object.userData.Width, object.userData.Height, etc.
   ```

2. **Display Controls**: Create UI controls matching your Blender parameters
   ```javascript
   // Creates sliders for Width, Height, Depth
   // Creates checkboxes for Boolean
   // Creates dropdowns for Menu
   ```

3. **Update Metadata**: Store parameter values in userData
   ```javascript
   // updateGeometryNodeParam()
   object.userData.Width = newValue;
   ```

4. **Simple Transformations**: Apply basic transforms (scale, position)
   ```javascript
   // For Width/Height/Depth - scales the model
   object.scale.x = width / 2;
   
   // For X/Y/Z - moves the model
   object.position.set(x, y, z);
   ```

### ❌ What We CANNOT Do:

1. **Execute Geometry Nodes**: The node graph doesn't exist in Three.js
2. **Regenerate Geometry**: Can't recreate the geometry node logic
3. **Complex Modifications**: Can't do operations like:
   - Subdivision
   - Procedural generation
   - Complex boolean operations
   - Mesh deformation based on nodes

## Current Implementation Details

### Parameter Extraction (`extractGeometryNodeParams`)

The code looks for parameters in 4 places:

1. **userData on scene**: `gltf.scene.userData`
2. **userData on objects**: Traverses all objects and checks `object.userData`
3. **Custom attributes**: Looks for attributes starting with `custom_` or `gn_`
4. **Extras**: Checks `gltf.parser.json.extras.geometryNodeParams`

### Parameter Updates (`updateGeometryNodeParam`)

When you change a parameter:

```javascript
// 1. Updates stored value
geometryNodeParams[paramName] = value;

// 2. Updates userData (for potential future use)
object.userData[paramName] = value;

// 3. Applies simple transformations
if (paramName === 'Width') {
    object.scale.x = width / 2;  // Simple scale
}
```

**Note**: This only does simple scaling/positioning. It doesn't regenerate geometry.

## Limitations & Solutions

### Problem: Geometry Doesn't Actually Change

**Current State**: When you change Width/Height/Depth, we only scale the existing geometry. The actual mesh topology doesn't change.

**Why**: Blender geometry nodes aren't running in Three.js.

### Solutions:

#### Option 1: Multiple Baked GLB Files (Recommended for Menu)
- Export separate GLB files for each Menu option (Box, Grid, Cone)
- Swap between them when Menu changes
- See `menu-geometry-handler.js` for implementation

#### Option 2: Real-time Geometry Generation
- Reimplement your geometry node logic in Three.js
- Use `advanced-example.js` as a starting point
- Requires rewriting the logic in JavaScript

#### Option 3: Shader-based Modifications
- Use vertex shaders for displacement/deformation
- Good for simple operations (waves, noise, scaling)
- See `advanced-example.js` for examples

#### Option 4: Compute Shaders (Advanced)
- Use WebGPU compute shaders for complex geometry modification
- Most powerful but complex to implement

## Example: Your Setup

Based on your Blender geometry nodes:

```
Group Inputs:
├─ Width → Controls cube/grid/cone width
├─ Height → Controls height
├─ Depth → Controls depth
├─ X, Y, Z → Position offset
├─ Integer → Some integer parameter
├─ Boolean → Toggle something
└─ Menu → Switch between Box/Grid/Cone

Current Three.js Behavior:
├─ Width/Height/Depth → Scales the loaded mesh
├─ X/Y/Z → Moves the mesh position
├─ Integer → Stored in userData (no effect)
├─ Boolean → Stored in userData (no effect)
└─ Menu → Logged to console (needs geometry swapping)
```

## What You Need to Do

### For Real-time Geometry Changes:

1. **For Menu Parameter** (Box/Grid/Cone):
   - Export 3 separate GLB files
   - Use `menu-geometry-handler.js` to swap them
   - OR implement geometry generation in Three.js

2. **For Width/Height/Depth**:
   - Current: Simple scaling (works but not true geometry change)
   - Better: Export multiple versions or implement in Three.js
   - Best: Use shaders for real-time modification

3. **For Complex Operations**:
   - Reimplement the geometry node logic in Three.js
   - Use `advanced-example.js` as reference
   - Consider compute shaders for complex operations

## Summary

**What we're doing:**
- ✅ Reading Blender custom properties (parameter metadata)
- ✅ Creating UI controls matching your Blender setup
- ✅ Storing parameter values
- ✅ Applying simple transforms (scale, position)

**What we're NOT doing:**
- ❌ Running Blender geometry nodes
- ❌ Regenerating geometry based on parameters
- ❌ Executing the node graph logic

**The key insight**: We're using Blender geometry nodes as a **design tool** to create the geometry, then exporting the **result** and **parameter metadata** to Three.js. The actual geometry modification happens in Blender, not at runtime.





