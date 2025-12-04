# Verify Your Setup is Working

## Step 1: Check if Script Ran in Blender ✅

If you see `bpy.ops.text.run_script()` in Blender, the script should have run. Check:

1. **Look at Blender's Console** (bottom of screen, or Window > Toggle System Console)
   - You should see messages like:
     ```
     Adding custom properties to: [ObjectName]
     Custom properties added:
       Width: 2.0
       Height: 2.0
       ...
     ```

2. **Verify Properties Were Added**:
   - Select your object
   - Go to Object Properties (orange cube icon)
   - Scroll down to "Custom Properties"
   - You should see: Width, Height, Depth, X, Y, Z, Integer, Boolean, Menu

## Step 2: Test Blender Server 🔧

1. **Make sure server is running**:
   ```bash
   python blender-server.py
   ```
   Should show: "✅ Blender Geometry Nodes Server running on http://localhost:8765"

2. **Test the connection** (in new terminal):
   ```bash
   python test-server-connection.py
   ```
   Should show: "✅ Geometry regeneration successful!"

## Step 3: Test Three.js Viewer 🌐

1. **Start Three.js** (in new terminal):
   ```bash
   npm install
   npm run dev
   ```

2. **Open browser** to the URL shown (usually http://localhost:5173)

3. **Check status**:
   - Should see: "✅ Blender Geometry Nodes: Active" in green
   - If red/warning: Server might not be running

4. **Load your GLB file**:
   - Click "Choose File"
   - Select your exported GLB file
   - Parameters should appear in controls

5. **Test parameter change**:
   - Adjust Width/Height/Depth sliders
   - Wait 300ms (debounce)
   - Geometry should regenerate using Blender!

## Quick Checklist

- [ ] Script ran in Blender (check console)
- [ ] Custom properties visible in Blender
- [ ] GLB exported with "Include > Custom Properties"
- [ ] Server running (port 8765)
- [ ] Three.js shows "Blender Geometry Nodes: Active"
- [ ] GLB file loads in Three.js
- [ ] Parameters appear in UI
- [ ] Changing parameters regenerates geometry

## Troubleshooting

### Script didn't run?
- Make sure object is selected
- Check Blender console for errors
- Try running again (Alt+P)

### Properties not showing?
- Check Object Properties > Custom Properties
- Make sure object is selected
- Re-run script if needed

### Server not connecting?
- Check server is running
- Verify port 8765 is not blocked
- Check firewall settings

### Three.js shows "not available"?
- Make sure server is running
- Check browser console (F12) for errors
- Verify server URL in `blender-geometry-service.js`

### Geometry doesn't regenerate?
- Check server console for Blender errors
- Check browser console (F12) for errors
- Verify Blender file path in `blender-server.py`
- Make sure object has custom properties

## Success Indicators

✅ **Everything working if:**
- Server console shows: "Received request with params..."
- Server console shows: "✅ Successfully sent GLB file"
- Browser shows: "✅ Blender Geometry Nodes: Active"
- Changing parameters updates geometry in real-time




