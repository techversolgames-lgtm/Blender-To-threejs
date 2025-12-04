"""
Test script to verify Blender connection and configuration
Run this before starting the server to check if everything is set up correctly
"""

import subprocess
import os
import sys

# Configuration (same as blender-server.py)
BLENDER_PATH = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
BLENDER_FILE = 'C:/Users/User/Downloads/GN_test.blend'

def test_blender():
    """Test if Blender can be executed"""
    print("Testing Blender executable...")
    try:
        result = subprocess.run(
            [BLENDER_PATH, '--version'],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            print(f"✅ Blender found: {BLENDER_PATH}")
            # Print first line of version
            if result.stdout:
                version_line = result.stdout.split('\n')[0]
                print(f"   {version_line}")
            return True
        else:
            print(f"❌ Blender returned error code: {result.returncode}")
            return False
    except FileNotFoundError:
        print(f"❌ Blender not found at: {BLENDER_PATH}")
        print("   Please set BLENDER_PATH environment variable")
        print("   Example: set BLENDER_PATH=C:/Program Files/Blender Foundation/Blender 4.0/blender.exe")
        return False
    except Exception as e:
        print(f"❌ Error testing Blender: {e}")
        return False

def test_blender_file():
    """Test if Blender file exists"""
    print("\nTesting Blender file...")
    if os.path.exists(BLENDER_FILE):
        print(f"✅ Blender file found: {BLENDER_FILE}")
        file_size = os.path.getsize(BLENDER_FILE) / (1024 * 1024)  # MB
        print(f"   Size: {file_size:.2f} MB")
        return True
    else:
        print(f"❌ Blender file not found: {BLENDER_FILE}")
        print("   Please set BLENDER_FILE environment variable")
        print("   Example: set BLENDER_FILE=C:/path/to/your/file.blend")
        return False

def test_blender_script():
    """Test if Blender can run a simple script"""
    print("\nTesting Blender script execution...")
    test_script = """
import bpy
print("Blender Python API working!")
"""
    
    try:
        result = subprocess.run(
            [BLENDER_PATH, '--background', '--python-expr', test_script],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0 and 'Blender Python API working!' in result.stdout:
            print("✅ Blender can execute Python scripts")
            return True
        else:
            print(f"❌ Blender script execution failed")
            print(f"   Return code: {result.returncode}")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error testing script execution: {e}")
        return False

def test_load_file():
    """Test if Blender can load the file"""
    print("\nTesting Blender file loading...")
    if not os.path.exists(BLENDER_FILE):
        print("⚠️  Skipping (file not found)")
        return False
    
    # Escape path for Windows
    blender_file_escaped = BLENDER_FILE.replace('\\', '\\\\')
    
    test_script = f"""
import bpy
import os
import sys

try:
    # Clear existing data
    bpy.ops.wm.read_homefile(app_template="")
    
    # Load file
    filepath = r"{blender_file_escaped}"
    if not os.path.exists(filepath):
        print("ERROR: File not found")
        sys.exit(1)
    
    bpy.ops.wm.open_mainfile(filepath=filepath)
    
    # Count objects
    mesh_count = sum(1 for obj in bpy.data.objects if obj.type == 'MESH')
    print(f"SUCCESS: Loaded file with {{mesh_count}} mesh objects")
    
    # List objects with custom properties
    objects_with_props = []
    for obj in bpy.data.objects:
        if obj.type == 'MESH':
            # Check for custom properties (keys() includes built-in properties, so filter)
            custom_props = [k for k in obj.keys() if k not in ['_RNA_UI']]
            if len(custom_props) > 0:
                objects_with_props.append(f"{{obj.name}} ({{len(custom_props)}} props)")
    
    if objects_with_props:
        print(f"Objects with custom properties:")
        for obj_info in objects_with_props:
            print(f"  - {{obj_info}}")
    else:
        print("⚠️  No objects with custom properties found")
        print("   (This is OK if you haven't added custom properties yet)")
        
except Exception as e:
    print(f"ERROR: {{str(e)}}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""
    
    try:
        with open('test_load_temp.py', 'w') as f:
            f.write(test_script)
        
        result = subprocess.run(
            [BLENDER_PATH, '--background', '--python', 'test_load_temp.py'],
            capture_output=True,
            text=True,
            timeout=30
        )
        
        os.remove('test_load_temp.py')
        
        if result.returncode == 0 and 'SUCCESS' in result.stdout:
            print("✅ Blender can load your file")
            # Print object info
            for line in result.stdout.split('\n'):
                if 'Objects with custom properties' in line or 'mesh objects' in line:
                    print(f"   {line}")
            return True
        else:
            print(f"❌ Failed to load file")
            print(f"   Return code: {result.returncode}")
            if result.stderr:
                print(f"   Error: {result.stderr}")
            if result.stdout:
                print(f"   Output: {result.stdout}")
            return False
    except Exception as e:
        print(f"❌ Error testing file load: {e}")
        if os.path.exists('test_load_temp.py'):
            os.remove('test_load_temp.py')
        return False

if __name__ == '__main__':
    print("=" * 60)
    print("Blender Connection Test")
    print("=" * 60)
    print()
    
    results = []
    results.append(("Blender Executable", test_blender()))
    results.append(("Blender File", test_blender_file()))
    results.append(("Script Execution", test_blender_script()))
    if os.path.exists(BLENDER_FILE):
        results.append(("File Loading", test_load_file()))
    
    print()
    print("=" * 60)
    print("Test Results:")
    print("=" * 60)
    
    all_passed = True
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
        if not result:
            all_passed = False
    
    print()
    if all_passed:
        print("✅ All tests passed! You can start the server.")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print()
        print("Configuration help:")
        print(f"  BLENDER_PATH={BLENDER_PATH}")
        print(f"  BLENDER_FILE={BLENDER_FILE}")
        sys.exit(1)

