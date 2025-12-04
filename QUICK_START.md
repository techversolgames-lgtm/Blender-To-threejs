# Quick Start Guide

## Step-by-Step Setup

### 1. Install Python ✅

**Windows:**
- Download from: https://www.python.org/downloads/
- Run installer
- ⚠️ **Check "Add Python to PATH"**
- Click "Install Now"

**Verify:**
```cmd
python --version
```

### 2. Install Blender (if not already installed)

- Download from: https://www.blender.org/download/
- Install normally
- Note the installation path (usually `C:\Program Files\Blender Foundation\Blender 4.0\`)

### 3. Configure Paths

Edit `blender-server.py`:

```python
# Line 20-21: Update these paths
BLENDER_PATH = 'C:/Program Files/Blender Foundation/Blender 4.0/blender.exe'
BLENDER_FILE = 'C:/path/to/your/geometry_nodes.blend'
```

**Or use environment variables:**
```cmd
set BLENDER_PATH=C:\Program Files\Blender Foundation\Blender 4.0\blender.exe
set BLENDER_FILE=C:\path\to\your\file.blend
```

### 4. Prepare Your Blender File

1. Open Blender
2. Create your geometry nodes setup
3. Add custom properties (run `blender_export_script.py` in Blender)
4. Save as `.blend` file
5. Note the file path

### 5. Test Connection

```cmd
python test-blender-connection.py
```

Should show:
```
✅ PASS - Blender Executable
✅ PASS - Blender File
✅ PASS - Script Execution
✅ PASS - File Loading
```

### 6. Start Blender Server

```cmd
python blender-server.py
```

Should show:
```
✅ Blender Geometry Nodes Server running on http://localhost:8765
📁 Blender file: [your file path]
🔧 Blender path: [blender path]
```

### 7. Start Three.js Viewer

In a new terminal:

```cmd
npm install
npm run dev
```

### 8. Open Browser

- Go to: http://localhost:5173 (or URL shown)
- You should see: "✅ Blender Geometry Nodes: Active" in green
- Load your GLB file
- Change parameters - geometry regenerates!

## Troubleshooting

### Python not found?
- Reinstall Python with "Add to PATH" checked
- Or use full path: `C:\Python312\python.exe`

### Blender not found?
- Check `BLENDER_PATH` in `blender-server.py`
- Use full path to `blender.exe`

### File not found?
- Check `BLENDER_FILE` path
- Use absolute path, not relative

### Server crashes?
- Run `python test-blender-connection.py` first
- Check error messages in console
- See `TROUBLESHOOTING.md` for details

## All Set!

Once everything is running:
- ✅ Python installed
- ✅ Blender server running (port 8765)
- ✅ Three.js viewer running (port 5173)
- ✅ Browser shows "Blender Geometry Nodes: Active"

You can now change parameters in Three.js and see geometry regenerate using actual Blender geometry nodes!




