# Debug: Parameters Not Showing

## Quick Check

1. **Open Browser Console** (F12)
2. **Load your GLB file**
3. **Look for these messages:**
   - "Extracted Parameters: {...}"
   - "Parameter keys: [...]"
   - "=== Debugging Parameter Extraction ==="

## Common Issues

### Issue 1: GLB Not Exported with Custom Properties

**Check:**
- Did you enable "Include > Custom Properties" when exporting?
- In Blender: File > Export > glTF 2.0
- Make sure "Include > Custom Properties" is checked ✅

**Fix:**
1. Re-export your GLB file
2. Make sure "Include > Custom Properties" is enabled
3. Load the new GLB file

### Issue 2: Custom Properties Not on Object

**Check:**
- In Blender, select your object
- Go to Object Properties > Custom Properties
- Do you see: Width, Height, Depth, X, Y, Z, Integer, Boolean, Menu?

**Fix:**
- If not, run `blender_export_script.py` again in Blender
- Or add them manually

### Issue 3: Parameters Not Extracted

**Check browser console for:**
- "No parameters found in GLB"
- Empty "Extracted Parameters: {}"

**The code should show default parameters anyway**, but if you see this, the GLB doesn't have custom properties.

## Expected Console Output

When loading a GLB with custom properties, you should see:

```
Model loaded: [GLTF object]
Extracted Parameters: {
  Width: {type: 'float', value: 2.0, ...},
  Height: {type: 'float', value: 2.0, ...},
  ...
}
Parameter keys: ['Width', 'Height', 'Depth', 'X', 'Y', 'Z', 'Integer', 'Boolean', 'Menu']
Object "Cube" userData: {Width: 2.0, Height: 2.0, ...}
```

## If Parameters Still Don't Show

The code has a **fallback** that should show default parameters even if none are found. If you're not seeing ANY parameters:

1. Check browser console for JavaScript errors
2. Make sure `createParameterControls()` is being called
3. Check if the parameter-controls div exists in HTML

## Quick Test

Try loading the GLB file again and check:
1. Browser console (F12) - what does it say?
2. Are there any errors?
3. What does "Extracted Parameters" show?




