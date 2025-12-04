"""
Script to fix Blender addon warnings by adding bl_info to files that are missing it.
This fixes the warnings for blender_server_ws4py.py and websocket.py in Blender's addons folder.
"""

import os
import sys

# Path to Blender's addons folder
BLENDER_ADDONS_PATH = os.path.expanduser(
    r"~\AppData\Roaming\Blender Foundation\Blender\4.5\scripts\addons"
)

# Files that need bl_info added
FILES_TO_FIX = [
    "blender_server_ws4py.py",
    "websocket.py"
]

# Minimal bl_info to add
BL_INFO_TEMPLATE = '''bl_info = {
    "name": "{name}",
    "author": "System",
    "version": (1, 0, 0),
    "blender": (4, 5, 0),
    "description": "System file - not an addon",
    "category": "System",
}
'''


def fix_file(filepath, filename):
    """Add bl_info to a file if it doesn't have it."""
    try:
        # Read the file
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if bl_info already exists
        if 'bl_info' in content:
            print(f"✓ {filename} already has bl_info, skipping...")
            return True
        
        # Generate bl_info
        name = filename.replace('.py', '').replace('_', ' ').title()
        bl_info = BL_INFO_TEMPLATE.format(name=name)
        
        # Add bl_info at the beginning (after any shebang or encoding)
        lines = content.split('\n')
        insert_index = 0
        
        # Skip shebang and encoding lines
        for i, line in enumerate(lines):
            if line.startswith('#') or line.startswith('# -*-') or not line.strip():
                insert_index = i + 1
            else:
                break
        
        # Insert bl_info
        lines.insert(insert_index, bl_info)
        new_content = '\n'.join(lines)
        
        # Write back
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"✓ Added bl_info to {filename}")
        return True
        
    except FileNotFoundError:
        print(f"✗ {filename} not found at {filepath}")
        return False
    except PermissionError:
        print(f"✗ Permission denied: {filepath}")
        print("  Try running this script as administrator or close Blender first")
        return False
    except Exception as e:
        print(f"✗ Error fixing {filename}: {e}")
        return False


def main():
    print("=" * 60)
    print("Blender Addon Warning Fixer")
    print("=" * 60)
    print(f"\nLooking for files in: {BLENDER_ADDONS_PATH}\n")
    
    if not os.path.exists(BLENDER_ADDONS_PATH):
        print(f"✗ Addons folder not found: {BLENDER_ADDONS_PATH}")
        print("\nPlease check your Blender version and update the path in this script.")
        return
    
    fixed_count = 0
    for filename in FILES_TO_FIX:
        filepath = os.path.join(BLENDER_ADDONS_PATH, filename)
        if fix_file(filepath, filename):
            fixed_count += 1
    
    print("\n" + "=" * 60)
    print(f"Fixed {fixed_count} out of {len(FILES_TO_FIX)} files")
    print("=" * 60)
    print("\n⚠️  IMPORTANT: Restart Blender for changes to take effect!")
    print("   The warnings should disappear after restarting.")


if __name__ == "__main__":
    main()

