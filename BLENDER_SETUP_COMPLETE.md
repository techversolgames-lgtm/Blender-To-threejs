# Complete Setup: Using Blender Geometry Nodes in Three.js

This guide shows you how to use **actual Blender geometry nodes** to regenerate geometry in real-time when parameters change in Three.js.

## How It Works

```
Three.js UI → Parameter Change → Blender Server → Regenerate Geometry → New GLB → Three.js
```

1. You change a parameter in the Three.js UI
2. Three.js sends the parameters to a Blender server
3. Blender runs your geometry nodes with new parameters
4. Blender exports a new GLB file
5. Three.js loads the new geometry and displays it

## Setup Instructions

### Step 1: Prepare Your Blender File

1. Open your Blender file with geometry nodes
2. Make sure your object has custom properties matching your Group Inputs:
   - Width, Height, Depth (Float)
   - X, Y, Z (Float)
   - Integer (Int)
   - Boolean (Bool)
   - Menu (Int)

3. Run the `blender_export_script.py` to add custom properties:
   - In Blender: Scripting workspace
   - Open `blender_export_script.py`
   - Run it (Alt+P)

### Step 2: Install Python Dependencies

```bash
# Make sure you have Python 3.7+
python --version

# No additional packages needed (uses standard library)
```

### Step 3: Configure Blender Server

Edit `blender-server.py` and set:

```python
BLENDER_PATH = 'blender'  # Or full path: 'C:/Program Files/Blender Foundation/Blender 4.0/blender.exe'
BLENDER_FILE = 'path/to/your/geometry_nodes.blend'  # Your Blender file path
PORT = 8765  # Server port (default)
```

### Step 4: Start Blender Server

```bash
python blender-server.py
```

You should see:
```
Blender Geometry Nodes Server running on http://localhost:8765
Make sure your Blender file is at: [your file path]
Press Ctrl+C to stop
```

### Step 5: Start Three.js Viewer

In a new terminal:

```bash
npm install
npm run dev
```

### Step 6: Test It!

1. Open the Three.js viewer in your browser
2. You should see: "✅ Blender Geometry Nodes: Active" in green
3. Load your GLB file
4. Change parameters - geometry will regenerate using Blender!

## Troubleshooting

### "Blender server not available"

**Problem**: Three.js can't connect to Blender server

**Solutions**:
1. Make sure `blender-server.py` is running
2. Check that Blender is in your PATH or set `BLENDER_PATH` correctly
3. Verify the Blender file path in `blender-server.py`
4. Check firewall isn't blocking port 8765

### "Object not found" error

**Problem**: Blender can't find your object

**Solution**: Edit `blender-server.py` and change:
```python
obj = bpy.data.objects.get("YourObjectName")  # Change to your object name
```

Or make sure your object is the active object when you save the .blend file.

### Geometry not updating

**Problem**: Parameters change but geometry stays the same

**Solutions**:
1. Check Blender console for errors
2. Verify custom properties are connected to geometry nodes
3. Make sure geometry nodes modifier is enabled
4. Check that parameters are being sent correctly (check browser console)

### Slow updates

**Problem**: Geometry regeneration takes too long

**Solutions**:
1. Reduce complexity of geometry nodes
2. Increase `UPDATE_DEBOUNCE_MS` in `main.js` (currently 300ms)
3. Optimize your Blender geometry nodes setup

## Advanced Configuration

### Change Server Port

In `blender-server.py`:
```python
PORT = 8765  # Change to your preferred port
```

In `blender-geometry-service.js`:
```javascript
const BLENDER_SERVER_URL = 'http://localhost:YOUR_PORT';
```

### Use Remote Server

If Blender server is on another machine:
```javascript
const BLENDER_SERVER_URL = 'http://192.168.1.100:8765';
```

### Custom Object Name

If your object has a specific name, update `blender-server.py`:
```python
obj = bpy.data.objects.get("MyCustomObjectName")
```

## How Parameters Are Sent

When you change a parameter, Three.js sends:

```json
{
  "params": {
    "Width": 3.0,
    "Height": 2.0,
    "Depth": 1.0,
    "X": 0.0,
    "Y": 0.0,
    "Z": 0.0,
    "Integer": 5,
    "Boolean": true,
    "Menu": 0
  }
}
```

Blender receives this, updates custom properties, and regenerates geometry.

## Performance Tips

1. **Debouncing**: Parameters are debounced (300ms) to avoid too many requests
2. **Caching**: Consider caching common parameter combinations
3. **Optimization**: Simplify geometry nodes for faster regeneration
4. **Async Loading**: Geometry loads asynchronously so UI stays responsive

## Alternative: Direct Blender Command

If you prefer not to use the server, you can call Blender directly:

```bash
blender --background --python blender-bridge.py '{"Width":3.0}' output.glb
```

But the server approach is recommended for real-time updates.

## Next Steps

- Customize parameter ranges and types
- Add more geometry node operations
- Implement caching for better performance
- Add error handling and retry logic




