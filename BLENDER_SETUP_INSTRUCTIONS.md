# Blender Setup Instructions for Your Geometry Nodes

Based on your geometry nodes setup with Group Inputs for Width, Height, Depth, X, Y, Z, Integer, Boolean, and Menu, here's how to export them for use in Three.js.

## Step 1: Add Custom Properties in Blender

### Option A: Using the Script (Recommended)

1. Open Blender
2. Select your object with geometry nodes
3. Go to **Scripting** workspace
4. Open the file `blender_export_script.py` and copy its contents
5. Paste into Blender's text editor
6. Run the script (Alt+P or click "Run Script")

This will add all the custom properties matching your Group Input nodes.

### Option B: Manual Setup

1. Select your object with geometry nodes
2. Go to **Object Properties** (orange cube icon)
3. Scroll down to **Custom Properties**
4. Click the **+** button for each parameter:

   - **Width**: Type = Float, Default = 2.0
   - **Height**: Type = Float, Default = 2.0
   - **Depth**: Type = Float, Default = 2.0
   - **X**: Type = Float, Default = 0.0
   - **Y**: Type = Float, Default = 0.0
   - **Z**: Type = Float, Default = 0.0
   - **Integer**: Type = Int, Default = 0
   - **Boolean**: Type = Bool, Default = False
   - **Menu**: Type = Int, Default = 0 (0=Box, 1=Grid, 2=Cone)

## Step 2: Connect Custom Properties to Geometry Nodes

In your Geometry Nodes editor:

1. Add an **Object Info** node
2. Use **Input > Object** to access custom properties
3. Connect these to your Group Input nodes

Alternatively, you can directly use the custom properties in your node setup:

```python
# In Blender Python console or geometry nodes:
# Access custom property: bpy.context.object["Width"]
```

## Step 3: Export to GLB

1. File > Export > glTF 2.0 (.glb/.gltf)
2. In the export settings:
   - ✅ Enable **Include > Custom Properties**
   - Choose **GLB** format (binary, recommended)
   - Set other export options as needed
3. Click **Export glTF 2.0**

## Step 4: Load in Three.js Viewer

1. Start the dev server: `npm run dev`
2. Open the browser
3. Click "Choose File" and select your exported GLB
4. The parameters should appear in the controls panel

## Handling the Menu Parameter

The Menu parameter switches between Box, Grid, and Cone. In Three.js, you have a few options:

### Option 1: Multiple GLB Files (Simplest)
- Export 3 separate GLB files (one for each menu option)
- In Three.js, swap between them when Menu changes

### Option 2: Single GLB with All Geometries
- Export all three geometries in one GLB
- Hide/show them based on Menu value

### Option 3: Real-time Geometry Generation
- Implement the geometry generation logic in Three.js
- Use the Menu parameter to switch between generation methods

## Testing Your Export

After exporting, you can verify the custom properties are included:

1. Load the GLB in the Three.js viewer
2. Open browser console (F12)
3. Check the logged "Geometry Node Parameters"
4. You should see all your parameters listed

## Troubleshooting

**Parameters not showing up?**
- Make sure "Include > Custom Properties" is enabled in export
- Check browser console for any errors
- Verify custom properties exist on the object (Object Properties > Custom Properties)

**Menu parameter not working?**
- Menu is exported as an integer (0, 1, 2)
- The viewer will show it as a dropdown if options are provided
- You may need to implement geometry swapping logic

**Values not updating the mesh?**
- Remember: Blender geometry nodes don't run in Three.js
- The viewer updates userData, but you need to implement the actual geometry modification
- See `advanced-example.js` for shader-based modifications





