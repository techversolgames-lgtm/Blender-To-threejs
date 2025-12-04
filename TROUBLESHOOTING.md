# Troubleshooting Blender Server Crashes

## Quick Fix Steps

### Step 1: Test Your Setup

Before running the server, test if everything works:

```bash
python test-blender-connection.py
```

This will check:
- ✅ Blender executable is found
- ✅ Blender file exists
- ✅ Blender can run Python scripts
- ✅ Blender can load your file

### Step 2: Configure Paths

Edit `blender-server.py` or set environment variables:

**Windows:**
```cmd
set BLENDER_PATH=C:\Program Files\Blender Foundation\Blender 4.0\blender.exe
set BLENDER_FILE=C:\path\to\your\geometry_nodes.blend
```

**Mac/Linux:**
```bash
export BLENDER_PATH=/Applications/Blender.app/Contents/MacOS/Blender
export BLENDER_FILE=/path/to/your/geometry_nodes.blend
```

### Step 3: Common Crash Causes & Fixes

#### Issue 1: Blender File Not Found
**Error**: `ERROR: Blender file not found`

**Fix**: 
- Make sure `BLENDER_FILE` points to your actual .blend file
- Use absolute path, not relative
- Check file permissions

#### Issue 2: Object Not Found
**Error**: `ERROR: No mesh object found`

**Fix**:
- Make sure your Blender file has at least one mesh object
- The object should have custom properties (Width, Height, etc.)
- Save your Blender file with the object selected

#### Issue 3: Blender Executable Not Found
**Error**: `FileNotFoundError` or `Blender not found`

**Fix**:
- Add Blender to your PATH, OR
- Set `BLENDER_PATH` to full path of blender.exe
- On Windows, use: `C:\Program Files\Blender Foundation\Blender 4.0\blender.exe`

#### Issue 4: Permission Errors
**Error**: `Permission denied` or can't write output file

**Fix**:
- Check write permissions in output directory
- Use a directory you have write access to
- On Windows, avoid system directories

#### Issue 5: Geometry Nodes Not Updating
**Error**: Geometry doesn't change when parameters update

**Fix**:
- Make sure custom properties are connected to geometry nodes
- Verify geometry nodes modifier is enabled
- Check that Group Input nodes are properly connected

## Debug Mode

To see what's happening, check the console output when you run:

```bash
python blender-server.py
```

You'll see:
- Blender errors
- Script execution results
- File paths being used

## Manual Test

Test Blender directly:

```bash
blender --background --python blender-bridge.py
```

Or test with a simple script:

```bash
blender --background --python-expr "import bpy; print('Working!')"
```

## Still Crashing?

1. **Check Blender Version**: Make sure you're using Blender 3.0+ (geometry nodes support)

2. **Test File Loading**:
   ```bash
   blender --background your_file.blend
   ```
   If this crashes, the file might be corrupted

3. **Check Console Output**: The server prints detailed error messages

4. **Simplify Test**: Try with a minimal Blender file first:
   - One cube
   - One custom property
   - Simple geometry nodes setup

5. **Memory Issues**: If file is very large, Blender might run out of memory
   - Close other applications
   - Use a smaller test file first

## Getting Help

If still having issues, check:
- Blender console output (when running server)
- Browser console (F12) for Three.js errors
- Server console for Python errors

Common error patterns:
- `ERROR: Object not found` → Object name issue
- `ERROR: Export failed` → File path or permission issue  
- `Blender crashed` → Usually file loading or memory issue




