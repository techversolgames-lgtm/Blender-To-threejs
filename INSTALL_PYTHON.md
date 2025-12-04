# Installing Python for Blender Server

## Quick Installation (Windows)

### Option 1: Official Python Installer (Recommended)

1. **Download Python**:
   - Go to: https://www.python.org/downloads/
   - Click "Download Python 3.12.x" (or latest version)
   - The installer will download automatically

2. **Run the Installer**:
   - Double-click the downloaded `.exe` file
   - ⚠️ **IMPORTANT**: Check "Add Python to PATH" checkbox
   - Click "Install Now"
   - Wait for installation to complete

3. **Verify Installation**:
   - Open Command Prompt (Win + R, type `cmd`, Enter)
   - Type: `python --version`
   - You should see: `Python 3.12.x` (or similar)

### Option 2: Microsoft Store (Easiest)

1. Open Microsoft Store
2. Search for "Python 3.12"
3. Click "Install"
4. Python will be automatically added to PATH

## Verify Python is Working

Open Command Prompt and run:

```cmd
python --version
```

You should see something like:
```
Python 3.12.0
```

## Install Required Packages

The Blender server uses only Python standard library, so **no additional packages needed**!

However, if you want to verify everything works:

```cmd
python -c "import http.server; print('OK')"
```

## Common Issues

### "python is not recognized"

**Problem**: Python not in PATH

**Solution**:
1. Reinstall Python and make sure "Add Python to PATH" is checked
2. OR manually add Python to PATH:
   - Find Python installation (usually `C:\Users\YourName\AppData\Local\Programs\Python\Python312`)
   - Add to System PATH (Control Panel → System → Advanced → Environment Variables)

### "pip is not recognized"

**Problem**: pip not installed or not in PATH

**Solution**:
- Reinstall Python with "pip" option checked
- OR use: `python -m pip` instead of just `pip`

## Test Your Setup

After installing Python, test it:

```cmd
python test-blender-connection.py
```

This will verify:
- ✅ Python is installed
- ✅ Python can run scripts
- ✅ Blender connection works

## Next Steps

Once Python is installed:

1. **Set up Blender paths** (edit `blender-server.py`):
   ```python
   BLENDER_PATH = 'C:/Program Files/Blender Foundation/Blender 4.0/blender.exe'
   BLENDER_FILE = 'C:/path/to/your/geometry_nodes.blend'
   ```

2. **Test the connection**:
   ```cmd
   python test-blender-connection.py
   ```

3. **Start the server**:
   ```cmd
   python blender-server.py
   ```

## Quick Check Commands

Run these in Command Prompt to verify everything:

```cmd
# Check Python version
python --version

# Check if Python can import required modules
python -c "import json, os, subprocess, tempfile, http.server; print('All modules OK')"

# Test Blender connection
python test-blender-connection.py
```

## Need Help?

If Python installation fails:
- Make sure you're downloading from python.org (official site)
- Check Windows version compatibility
- Try running installer as Administrator
- Check Windows Defender isn't blocking installation




