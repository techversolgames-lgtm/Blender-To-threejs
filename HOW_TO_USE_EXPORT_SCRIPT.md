# How to Use blender_export_script.py

## ⚠️ Important

**DO NOT run this script from command line!** It will fail with `ModuleNotFoundError: No module named 'bpy'`.

The `bpy` module only exists when Python runs **inside Blender**, not in regular Python.

## Correct Way to Use

### Step 1: Open Blender
- Launch Blender
- Open your file with geometry nodes

### Step 2: Open Scripting Workspace
- Click on "Scripting" tab at the top (next to Layout, Modeling, etc.)
- Or press `Ctrl+PageDown` to switch to Scripting workspace

### Step 3: Create New Script
- Click "New" button in the text editor
- This creates a new text file

### Step 4: Paste the Script
- Open `blender_export_script.py` in a text editor
- Copy the entire contents
- Paste into Blender's text editor

### Step 5: Select Your Object
- Switch to 3D Viewport (or keep Scripting open)
- Click on your object that has geometry nodes
- Make sure it's selected (orange outline)

### Step 6: Run the Script
You have 3 options:
1. **Press `Alt+P`** (easiest)
2. **Click "Run Script" button** (top of text editor)
3. **Menu: Script > Run Script**

### Step 7: Verify
- Check the console/terminal at the bottom
- You should see messages like:
  ```
  Custom properties added:
    Width: 2.0
    Height: 2.0
    ...
  ```

### Step 8: Export
- File > Export > glTF 2.0 (.glb/.gltf)
- Enable "Include > Custom Properties"
- Export

## Alternative: Use Blender's Built-in Method

If you prefer not to use the script:

1. Select your object
2. Go to Object Properties (orange cube icon)
3. Scroll to "Custom Properties"
4. Click "+" to add each property:
   - Width (Float, 2.0)
   - Height (Float, 2.0)
   - Depth (Float, 2.0)
   - X (Float, 0.0)
   - Y (Float, 0.0)
   - Z (Float, 0.0)
   - Integer (Int, 0)
   - Boolean (Bool, False)
   - Menu (Int, 0)

## Troubleshooting

### "No module named 'bpy'"
- **You're running it from command line** - Don't do that!
- Run it inside Blender instead

### "No active object"
- Make sure you selected your object before running
- Click on the object in 3D Viewport

### Properties not showing up
- Make sure object is selected
- Check console for error messages
- Verify the script ran successfully

## Quick Reference

```
✅ DO: Run inside Blender (Scripting workspace)
❌ DON'T: Run with `python blender_export_script.py`
```

The script is just a helper - you can also add custom properties manually in Blender's UI!




