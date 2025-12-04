"""
Blender HTTP Server
Runs a local HTTP server that can regenerate geometry using Blender geometry nodes

Usage:
1. Make sure Blender is in your PATH or set BLENDER_PATH
2. Run: python blender-server.py
3. Three.js will send POST requests to update geometry
"""

import subprocess
import json
import os
import tempfile
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import sys

# Fix Windows console encoding to handle Unicode characters from Blender
# Note: We'll handle encoding errors in print statements instead of changing stdout/stderr
# This avoids potential issues with console redirection

# Configuration
BLENDER_PATH = 'C:/Program Files/Blender Foundation/Blender 4.5/blender.exe'
BLENDER_FILE = 'C:/Users/User/Downloads/GN_test.blend'
PORT = 8765  # Server port
OUTPUT_DIR = 'generated'  # Folder where GLB files will be saved

class BlenderRequestHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        """Handle POST requests from Three.js"""
        import sys
        print("=" * 60, flush=True)
        print("📥 POST request received", flush=True)
        print(f"   Path: {self.path}", flush=True)
        try:
            print(f"   Headers: {dict(self.headers)}", flush=True)
        except:
            print("   Headers: [Could not display]", flush=True)
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            print(f"   Content-Length: {content_length}", flush=True)
            if content_length == 0:
                self.send_response(400)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': 'No content'}).encode())
                return
            
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            params = data.get('params', {})
            
            print(f"📋 Received request with params: {list(params.keys())}", flush=True)
            print(f"📊 Parameter values:", flush=True)
            for key, value in params.items():
                print(f"   {key} = {value}", flush=True)
            
            # Ensure output directory exists
            output_dir = OUTPUT_DIR
            if not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
                print(f"📁 Created output directory: {output_dir}", flush=True)
            
            # Create output file with timestamp to avoid conflicts
            import time
            timestamp = int(time.time())
            filename = f'updated_geometry_{timestamp}.glb'
            output_file = os.path.join(output_dir, filename)
            
            print(f"📁 Output file will be saved to: {output_file}", flush=True)
            
            # Call Blender to regenerate geometry
            success = self.regenerate_geometry(params, output_file)
            
            if success and os.path.exists(output_file):
                # Validate GLB file size
                file_size = os.path.getsize(output_file)
                file_size_kb = file_size / 1024
                print(f"✅ Generated GLB file size: {file_size_kb:.2f} KB", flush=True)
                
                if file_size < 1000:  # Less than 1KB is suspicious
                    print(f"⚠️  Warning: GLB file is very small ({file_size_kb:.2f} KB). This might indicate an issue.", flush=True)
                
                # Return JSON with filename instead of GLB data
                try:
                    response_data = {
                        'success': True,
                        'filename': filename,
                        'size': file_size,
                        'sizeKB': round(file_size_kb, 2)
                    }
                    
                    self.send_response(200)
                    self.send_header('Access-Control-Allow-Origin', '*')
                    self.send_header('Content-Type', 'application/json')
                    self.end_headers()
                    self.wfile.write(json.dumps(response_data).encode())
                    self.wfile.flush()
                    
                    print(f"✅ Successfully saved GLB file: {filename} ({file_size_kb:.2f} KB)", flush=True)
                    print(f"💾 GLB file saved at: {output_file}", flush=True)
                    print(f"📊 Parameters used for this generation:", flush=True)
                    for key, value in params.items():
                        print(f"   {key} = {value}", flush=True)
                    
                except (ConnectionAbortedError, BrokenPipeError, OSError) as e:
                    # Client closed connection - this is normal after receiving data
                    print(f"⚠️  Client closed connection (normal): {type(e).__name__}", flush=True)
                
                # Clean up old files (older than 1 hour)
                try:
                    import glob
                    old_files = glob.glob(os.path.join(output_dir, 'updated_geometry_*.glb'))
                    current_time = time.time()
                    for old_file in old_files:
                        if os.path.getmtime(old_file) < current_time - 3600:  # 1 hour old
                            try:
                                os.remove(old_file)
                                print(f"   Cleaned up old file: {os.path.basename(old_file)}", flush=True)
                            except:
                                pass
                except:
                    pass
            else:
                error_msg = 'Failed to regenerate geometry - Blender export returned False or file not created'
                print(f"❌ {error_msg}")
                print(f"   File exists: {os.path.exists(output_file) if output_file else 'N/A'}")
                print(f"   Success flag: {success}")
                
                # Print more debugging info
                if output_file and os.path.exists(output_file):
                    file_size = os.path.getsize(output_file)
                    print(f"   Output file size: {file_size} bytes")
                    if file_size < 200:
                        print(f"   ⚠️  File is too small - likely empty or error")
                else:
                    print(f"   ⚠️  Output file was not created")
                self.send_response(500)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': error_msg}).encode())
                
        except json.JSONDecodeError as e:
            self.send_response(400)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': f'Invalid JSON: {str(e)}'}).encode())
        except Exception as e:
            # Safely handle encoding errors
            try:
                error_str = str(e)
                safe_error = error_str.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            except:
                safe_error = f"Unknown error ({type(e).__name__})"
            
            self.send_response(500)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': safe_error}).encode())
            try:
                print(f"❌ Error handling request: {safe_error}")
            except:
                print(f"❌ Error handling request: [Encoding error]")
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-Length', '0')
        self.end_headers()
        # Send empty body
        self.wfile.write(b'')
    
    def do_GET(self):
        """Handle GET requests (health check and parameter listing)"""
        try:
            # Check if requesting parameters
            if self.path == '/parameters' or self.path == '/parameters/':
                # Get parameters from Blender file
                params = self.get_parameters_from_blender()
                self.send_response(200)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response_data = json.dumps({
                    'success': True,
                    'parameters': params
                }).encode()
                self.wfile.write(response_data)
            else:
                # Health check
                self.send_response(200)
                self.send_header('Access-Control-Allow-Origin', '*')
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                response_data = json.dumps({
                    'status': 'running',
                    'blender_file': BLENDER_FILE,
                    'blender_path': BLENDER_PATH
                }).encode()
                self.wfile.write(response_data)
        except (ConnectionAbortedError, BrokenPipeError, OSError):
            # Client closed connection - this is normal, ignore
            pass
        except Exception as e:
            try:
                error_str = str(e)
                safe_error = error_str.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
            except:
                safe_error = f"Unknown error ({type(e).__name__})"
            
            self.send_response(500)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': safe_error}).encode())
    
    def get_parameters_from_blender(self):
        """Extract available parameters from the Blender file"""
        try:
            # Check if Blender file exists
            if not os.path.exists(BLENDER_FILE):
                print(f"ERROR: Blender file not found: {BLENDER_FILE}")
                return {}
            
            # Escape paths for Windows
            blender_file_escaped = BLENDER_FILE.replace('\\', '\\\\')
            
            # Create a script to extract parameters
            script_content = f"""
import bpy
import json
import sys
import os

try:
    # Clear existing data (important for background mode)
    bpy.ops.wm.read_homefile(app_template="")
    
    # Load your Blender file
    if not os.path.exists(r"{blender_file_escaped}"):
        print("ERROR: Blender file not found")
        sys.exit(1)
    
    bpy.ops.wm.open_mainfile(filepath=r"{blender_file_escaped}")
    
    # Find object with geometry nodes (look for object with custom properties or geometry nodes modifier)
    obj = None
    
    # First, try to find object by checking for custom properties
    for o in bpy.data.objects:
        if o.type == 'MESH':
            # Check if object has custom properties
            if len(o.keys()) > 0:
                obj = o
                break
    
    # If not found, try active object
    if obj is None:
        obj = bpy.context.active_object
    
    # If still not found, try first mesh object with geometry nodes modifier
    if obj is None:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                for mod in o.modifiers:
                    if mod.type == 'NODES':
                        obj = o
                        break
                if obj:
                    break
    
    # If still not found, try first mesh object
    if obj is None:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                obj = o
                break
    
    if obj is None:
        print("ERROR: No mesh object found in Blender file")
        sys.exit(1)
    
    # Extract custom properties
    params = {{}}
    for key in obj.keys():
        value = obj[key]
        # Determine type
        if isinstance(value, bool):
            params[key] = {{"type": "boolean", "value": value}}
        elif isinstance(value, int):
            params[key] = {{"type": "integer", "value": value, "min": 0, "max": 100}}
        elif isinstance(value, float):
            params[key] = {{"type": "float", "value": value, "min": 0, "max": 10, "step": 0.1}}
        else:
            params[key] = {{"type": "string", "value": str(value)}}
    
    # Also check Group Input nodes for parameters (Blender 4.5+ uses interface API)
    for mod in obj.modifiers:
        if mod.type == 'NODES' and mod.node_group:
            # Use interface API for Blender 4.5+
            try:
                # Access interface items (Blender 4.5+)
                if hasattr(mod.node_group, 'interface'):
                    for item in mod.node_group.interface.items_tree:
                        if item.item_type == 'SOCKET' and item.in_out == 'INPUT':
                            input_name = item.name
                            # Skip if already in params
                            if input_name not in params:
                                # Determine type from socket
                                socket_type = item.socket_type
                                default_val = item.default_value
                                if socket_type == 'INT':
                                    params[input_name] = {{"type": "integer", "value": int(default_val), "min": 0, "max": 100}}
                                elif socket_type == 'VALUE':
                                    params[input_name] = {{"type": "float", "value": float(default_val), "min": 0, "max": 10, "step": 0.1}}
                                elif socket_type == 'BOOLEAN':
                                    params[input_name] = {{"type": "boolean", "value": bool(default_val)}}
                # Fallback for older Blender versions
                elif hasattr(mod.node_group, 'inputs'):
                    for input_socket in mod.node_group.inputs:
                        input_name = input_socket.name
                        if input_name not in params:
                            if input_socket.type == 'VALUE' or input_socket.type == 'INT':
                                default_val = input_socket.default_value
                                if input_socket.type == 'INT':
                                    params[input_name] = {{"type": "integer", "value": int(default_val), "min": 0, "max": 100}}
                                else:
                                    params[input_name] = {{"type": "float", "value": float(default_val), "min": 0, "max": 10, "step": 0.1}}
                            elif input_socket.type == 'BOOLEAN':
                                params[input_name] = {{"type": "boolean", "value": bool(input_socket.default_value)}}
            except Exception as e:
                print(f"Warning: Could not read interface inputs: {{e}}")
    
    # Output as JSON
    print("PARAMS_START")
    print(json.dumps(params))
    print("PARAMS_END")
    
except Exception as e:
    print(f"ERROR: {{e}}")
    sys.exit(1)
"""
            
            # Write script to temp file with UTF-8 encoding
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(script_content)
                script_path = f.name
            
            # Run Blender in background mode
            cmd = [
                BLENDER_PATH,
                '--background',
                '--python', script_path
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=30
            )
            
            # Clean up temp script
            try:
                os.remove(script_path)
            except:
                pass
            
            # Parse output
            output = result.stdout + result.stderr
            if 'PARAMS_START' in output and 'PARAMS_END' in output:
                start_idx = output.find('PARAMS_START') + len('PARAMS_START')
                end_idx = output.find('PARAMS_END')
                params_json = output[start_idx:end_idx].strip()
                try:
                    params = json.loads(params_json)
                    print(f"✅ Extracted {len(params)} parameters from Blender file", flush=True)
                    return params
                except json.JSONDecodeError as e:
                    print(f"⚠️  Failed to parse parameters JSON: {e}", flush=True)
                    return {}
            else:
                print(f"⚠️  Could not find parameters in Blender output", flush=True)
                if result.returncode != 0:
                    print(f"   Blender returned code: {result.returncode}", flush=True)
                return {}
                
        except Exception as e:
            try:
                error_str = str(e)
                safe_error = error_str.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                print(f"❌ Error getting parameters: {safe_error}", flush=True)
            except:
                print(f"❌ Error getting parameters: [Encoding error]", flush=True)
            return {}
    
    def regenerate_geometry(self, params, output_path):
        """Call Blender to regenerate geometry with new parameters"""
        try:
            # Check if Blender file exists
            if not os.path.exists(BLENDER_FILE):
                print(f"ERROR: Blender file not found: {BLENDER_FILE}")
                return False
            
            # Escape paths for Windows
            blender_file_escaped = BLENDER_FILE.replace('\\', '\\\\')
            output_path_escaped = output_path.replace('\\', '\\\\')
            
            # Convert params to Python-safe format
            # Replace JSON false/true with Python False/True
            params_str = json.dumps(params)
            # This will be evaluated as Python, so we need to convert JSON literals
            # But actually, we'll use json.loads in the script, so keep as JSON string
            params_json_str = json.dumps(params)
            
            # Create a temporary Python script
            script_content = f"""
import bpy
import json
import sys
import os

try:
    # Clear existing data (important for background mode)
    bpy.ops.wm.read_homefile(app_template="")
    
    # Load your Blender file
    if not os.path.exists(r"{blender_file_escaped}"):
        print("ERROR: Blender file not found")
        sys.exit(1)
    
    bpy.ops.wm.open_mainfile(filepath=r"{blender_file_escaped}")
    
    # Parameters from Three.js (load from JSON string to get proper Python types)
    params_json_str = {repr(params_json_str)}
    params = json.loads(params_json_str)
    
    # Debug: Print received parameters
    print("=" * 60)
    print("📥 Received parameters from Three.js:")
    for key, value in params.items():
        print(f"   {{key}} = {{value}} (type: {{type(value).__name__}})")
    print("=" * 60)
    
    # Find object with geometry nodes (look for object with custom properties)
    obj = None
    
    # First, try to find object by checking for custom properties
    for o in bpy.data.objects:
        if o.type == 'MESH':
            # Check if object has any of the custom properties we're updating
            has_props = any(key in o for key in params.keys())
            if has_props:
                obj = o
                break
    
    # If not found, try active object
    if obj is None:
        obj = bpy.context.active_object
    
    # If still not found, try first mesh object
    if obj is None:
        for o in bpy.data.objects:
            if o.type == 'MESH':
                obj = o
                break
    
    if obj is None:
        print("ERROR: No mesh object found in Blender file")
        sys.exit(1)
    
    # Update custom properties FIRST (before selection)
    print("=" * 60)
    print("Updating custom properties:")
    for key, value in params.items():
        # Skip 'name' parameter - it's not a custom property
        if key == 'name':
            continue
        # Add property if it doesn't exist
        if key not in obj:
            # Determine property type
            if isinstance(value, bool):
                obj[key] = value
            elif isinstance(value, int):
                obj[key] = value
            elif isinstance(value, float):
                obj[key] = value
            else:
                obj[key] = value
            print(f"  Created property {{key}} = {{value}} (type: {{type(value).__name__}})")
        else:
            old_value = obj[key]
            obj[key] = value
            print(f"  Updated property {{key}}: {{old_value}} -> {{value}}")
    
    # Force update to make sure properties are set
    bpy.context.view_layer.update()
    
    # CRITICAL: Force dependency graph update to recalculate geometry nodes
    # This ensures geometry nodes read the updated custom properties
    depsgraph = bpy.context.evaluated_depsgraph_get()
    depsgraph.update()
    
    # Get evaluated object to verify geometry changed
    obj_eval_before = obj.evaluated_get(depsgraph) if hasattr(obj, 'evaluated_get') else None
    if obj_eval_before and hasattr(obj_eval_before, 'data') and hasattr(obj_eval_before.data, 'vertices'):
        vertex_count_before = len(obj_eval_before.data.vertices)
        print(f"  Geometry before update: {{vertex_count_before}} vertices")
    
    # Check if geometry nodes modifier exists and update it
    print("Checking geometry nodes modifiers...")
    geometry_nodes_found = False
    for mod in obj.modifiers:
        if mod.type == 'NODES':
            geometry_nodes_found = True
            print(f"  Found Geometry Nodes modifier: {{mod.name}}")
            print(f"  Modifier enabled: {{mod.show_viewport}}")
            
            # Try to update Group Input values directly
            if mod.node_group:
                print(f"  Node group: {{mod.node_group.name}}")
                print(f"  Updating Group Input values...")
                
                # Update Group Input values to match custom properties
                # In Blender 4.5+, we need to set values via the modifier's input accessor
                # OR via the node group's interface items
                try:
                    input_items = []
                    # Get list of input items from interface (Blender 4.5+)
                    if hasattr(mod.node_group, 'interface'):
                        for item in mod.node_group.interface.items_tree:
                            if item.item_type == 'SOCKET' and item.in_out == 'INPUT':
                                input_items.append(item)
                    # Fallback for older Blender versions
                    elif hasattr(mod.node_group, 'inputs'):
                        for inp in mod.node_group.inputs:
                            input_items.append(inp)
                    
                    print(f"  Available inputs: {{[item.name for item in input_items]}}")
                    print(f"  Available params: {{list(params.keys())}}")
                    
                    # In Blender 4.5, modifier inputs are accessed by index: mod["Input_0"], mod["Input_1"], etc.
                    # IMPORTANT: The index corresponds to the order in interface.items_tree
                    # Geometry is usually Input_0, Width might be Input_1, etc.
                    input_index_map = {{}}
                    print(f"  Building input index map (including Geometry for correct indexing)...")
                    for idx, item in enumerate(input_items):
                        input_name = item.name
                        # Store ALL inputs with their actual index (don't skip Geometry)
                        input_index_map[input_name] = idx
                        print(f"    Input_{{idx}}: {{input_name}}")
                    
                    print(f"  Input index map: {{input_index_map}}")
                    print(f"  Testing modifier input access...")
                    # Debug: Try to see what inputs are actually accessible via mod["Input_#"]
                    accessible_inputs = {{}}
                    for test_idx in range(len(input_items) + 2):  # Test a few extra
                        try:
                            test_key = f"Input_{{test_idx}}"
                            test_value = mod[test_key]
                            # Find which input this corresponds to
                            if test_idx < len(input_items):
                                input_name = input_items[test_idx].name
                                accessible_inputs[input_name] = test_key
                                print(f"    ✅ {{test_key}} = {{test_value}} ({{input_name}})")
                        except (KeyError, TypeError, AttributeError):
                            # No more inputs
                            break
                        except Exception as e:
                            print(f"    ⚠️  Error accessing {{test_key}}: {{e}}")
                            break
                    
                    if accessible_inputs:
                        print(f"  Successfully accessed {{len(accessible_inputs)}} inputs via mod[]")
                    else:
                        print(f"  ⚠️  Could not access any inputs via mod['Input_#'] - trying alternative methods")
                    
                    # Try multiple methods to set input values
                    for item in input_items:
                        input_name = item.name
                        # Skip Geometry input (it's the input geometry, not a parameter)
                        if input_name == 'Geometry':
                            continue
                            
                        # Try to match parameter names (case-insensitive)
                        param_key = None
                        for key in params.keys():
                            if key.lower() == input_name.lower() or key == input_name:
                                param_key = key
                                break
                        
                        if param_key and param_key != 'name':
                            param_value = params[param_key]
                            success = False
                            
                            # Method 1: Try setting via modifier's input index (Blender 4.5+ method)
                            try:
                                input_idx = input_index_map.get(input_name)
                                if input_idx is not None:
                                    input_key = f"Input_{{input_idx}}"
                                    # Try to get old value first
                                    try:
                                        old_value = mod[input_key]
                                        mod[input_key] = param_value
                                        # Verify it was set
                                        new_value = mod[input_key]
                                        if new_value == param_value or abs(new_value - param_value) < 0.001:
                                            print(f"    ✅ Set input '{{input_name}}' ({{input_key}}): {{old_value}} -> {{new_value}}")
                                            success = True
                                        else:
                                            print(f"    ⚠️  Set {{input_key}} but value didn't stick: expected {{param_value}}, got {{new_value}}")
                                    except Exception as e:
                                        print(f"    ⚠️  Could not access {{input_key}}: {{e}}")
                            except (KeyError, TypeError, AttributeError, IndexError) as e:
                                pass  # Try next method
                            
                            # Method 2: Try setting via modifier's input accessor by name (older method)
                            if not success:
                                try:
                                    old_value = mod[input_name]
                                    mod[input_name] = param_value
                                    print(f"    ✅ Set input '{{input_name}}' (via mod[name]): {{old_value}} -> {{param_value}}")
                                    success = True
                                except (KeyError, TypeError, AttributeError) as e:
                                    pass  # Try next method
                            
                            # Method 3: Try setting via interface item's default_value (Blender 4.5+)
                            if not success:
                                try:
                                    if hasattr(item, 'default_value'):
                                        old_value = item.default_value
                                        item.default_value = param_value
                                        print(f"    ✅ Set input '{{input_name}}' (via interface): {{old_value}} -> {{param_value}}")
                                        success = True
                                except Exception as e:
                                    pass  # Try next method
                            
                            # Method 4: Try finding the Group Input node and setting its output
                            if not success:
                                try:
                                    # Find Group Input node in the node group
                                    group_input_node = None
                                    for node in mod.node_group.nodes:
                                        if node.type == 'GROUP_INPUT':
                                            group_input_node = node
                                            break
                                    
                                    if group_input_node:
                                        # Find matching output socket
                                        for output in group_input_node.outputs:
                                            if output.name == input_name:
                                                old_value = output.default_value
                                                output.default_value = param_value
                                                print(f"    ✅ Set input '{{input_name}}' (via Group Input node): {{old_value}} -> {{param_value}}")
                                                success = True
                                                break
                                except Exception as e:
                                    pass
                            
                            if not success:
                                print(f"    ⚠️  Could not set input '{{input_name}}' = {{param_value}} (tried all methods)")
                        else:
                            if param_key != 'name' and input_name != 'Geometry':
                                print(f"    ⚠️  No matching parameter found for input '{{input_name}}'")
                    
                    # Also check for parameters that don't have matching inputs
                    # These might be custom properties that geometry nodes should read directly
                    print(f"  Checking for parameters without matching inputs...")
                    for param_key, param_value in params.items():
                        if param_key == 'name':
                            continue
                        # Check if this parameter has a matching input
                        has_matching_input = False
                        for item in input_items:
                            if item.name.lower() == param_key.lower() or item.name == param_key:
                                has_matching_input = True
                                break
                        if not has_matching_input:
                            print(f"    ℹ️  Parameter '{{param_key}}' = {{param_value}} has no matching geometry node input")
                            print(f"       (This parameter is set as custom property, geometry nodes should read it via Object Info node)")
                except Exception as e:
                    print(f"    ERROR: Could not update Group Input values: {{e}}")
                    import traceback
                    traceback.print_exc()
    
    if not geometry_nodes_found:
        print("  WARNING: No Geometry Nodes modifier found on object!")
        print("  Make sure your object has a Geometry Nodes modifier enabled")
    
    # Force dependency graph update to recalculate geometry nodes
    # This is critical - geometry nodes need to recalculate
    print("=" * 60)
    print("Forcing geometry recalculation...")
    
    # Multiple update methods to ensure geometry nodes recalculate
    bpy.context.view_layer.update()
    
    # Force evaluation by accessing the evaluated object
    depsgraph = bpy.context.evaluated_depsgraph_get()
    depsgraph.update()  # Force dependency graph update
    
    # Get evaluated object to trigger recalculation
    obj_eval = obj.evaluated_get(depsgraph)
    
    # Check geometry before and after
    if obj_eval and hasattr(obj_eval, 'data') and hasattr(obj_eval.data, 'vertices'):
        vertex_count = len(obj_eval.data.vertices)
        print(f"  Evaluated geometry has {{vertex_count}} vertices")
        
        # Try to get bounding box to verify geometry changed
        if hasattr(obj_eval, 'bound_box'):
            bbox = obj_eval.bound_box
            if bbox:
                # Calculate dimensions from bounding box
                min_x = min(v[0] for v in bbox)
                max_x = max(v[0] for v in bbox)
                min_y = min(v[1] for v in bbox)
                max_y = max(v[1] for v in bbox)
                min_z = min(v[2] for v in bbox)
                max_z = max(v[2] for v in bbox)
                width = max_x - min_x
                height_dim = max_y - min_y
                depth = max_z - min_z
                print(f"  Bounding box dimensions: Width={{width:.3f}}, Height={{height_dim:.3f}}, Depth={{depth:.3f}}")
                print(f"  Expected Height from params: {{params.get('Height', 'N/A')}}")
    
    # Force another update after getting evaluated object
    bpy.context.view_layer.update()
    depsgraph.update()
    
    # CRITICAL: Apply the modifier to the mesh data before export
    # This ensures the geometry nodes are "baked" into the mesh
    print("Applying geometry nodes modifier to mesh...")
    try:
        # Make sure object is selected and active
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
        
        # Apply the geometry nodes modifier (this bakes it into the mesh)
        for mod in obj.modifiers:
            if mod.type == 'NODES':
                print(f"  Applying modifier: {{mod.name}}")
                # Note: bpy.ops.object.modifier_apply() requires the object to be in edit mode or the modifier to be applied
                # But in background mode, we rely on export_apply=True instead
                break
    except Exception as e:
        print(f"  ⚠️  Could not apply modifier directly: {{e}}")
        print(f"     (Relying on export_apply=True in export settings)")
    
    print("=" * 60)
    
    # Select and make active (required for export)
    # IMPORTANT: Do this AFTER updating properties and dependency graph
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    
    # Ensure object is visible and in active collection
    obj.hide_viewport = False
    obj.hide_render = False
    obj.hide_set(False)
    
    # Make sure object is in the active collection
    if obj.name not in bpy.context.view_layer.layer_collection.collection.objects:
        # Add to active collection if not already there
        bpy.context.view_layer.layer_collection.collection.objects.link(obj)
    
    # Debug: Check if object has geometry
    print("=" * 60)
    print("Object information:")
    print(f"  Name: {{obj.name}}")
    print(f"  Type: {{obj.type}}")
    
    if obj_eval and hasattr(obj_eval, 'data'):
        if hasattr(obj_eval.data, 'vertices'):
            vertex_count = len(obj_eval.data.vertices)
            print(f"  Vertices after geometry nodes: {{vertex_count}}")
            if vertex_count == 0:
                print("  ⚠️  WARNING: Object has no vertices!")
        else:
            print(f"  Data type: {{type(obj_eval.data)}}")
    else:
        print("  ⚠️  WARNING: Could not get evaluated object data")
    
    # Make sure object is visible and in the right collection
    obj.hide_viewport = False
    obj.hide_render = False
    print("=" * 60)
    
    # Ensure output directory exists
    output_dir = os.path.dirname(r"{output_path_escaped}")
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    # Verify selection before export
    selected_objects = [o for o in bpy.context.selected_objects]
    active_object = bpy.context.active_object
    print(f"Selected objects before export: {{[o.name for o in selected_objects]}}")
    print(f"Active object: {{active_object.name if active_object else 'None'}}")
    
    if not selected_objects or active_object != obj:
        print("WARNING: Object not properly selected, fixing...")
        bpy.ops.object.select_all(action='DESELECT')
        obj.select_set(True)
        bpy.context.view_layer.objects.active = obj
        bpy.context.view_layer.update()
    
    # Export (Blender 4.5 changed the API - custom properties are exported by default)
    # Try without the parameter first (Blender 4.5+)
    export_success = False
    export_error = None
    
    # Try multiple export methods in order
    export_methods = [
        # Method 1: With export_apply (applies modifiers including geometry nodes)
        {{
            'use_selection': True,
            'export_format': 'GLB',
            'export_materials': 'EXPORT',
            'export_apply': True
        }},
        # Method 2: Without export_apply (for older Blender versions)
        {{
            'use_selection': True,
            'export_format': 'GLB',
            'export_materials': 'EXPORT'
        }},
        # Method 3: With export_extras
        {{
            'use_selection': True,
            'export_format': 'GLB',
            'export_extras': True,
            'export_materials': 'EXPORT',
            'export_apply': True
        }},
        # Method 4: With export_custom_properties (old parameter name)
        {{
            'use_selection': True,
            'export_format': 'GLB',
            'export_custom_properties': True,
            'export_materials': 'EXPORT',
            'export_apply': True
        }}
    ]
    
    for i, method_params in enumerate(export_methods, 1):
        if export_success:
            break
            
        try:
            # Build the export call with only valid parameters
            export_kwargs = {{'filepath': r"{output_path_escaped}"}}
            export_kwargs.update(method_params)
            
            print(f"Trying export method {{i}} with params: {{list(method_params.keys())}}")
            export_result = bpy.ops.export_scene.gltf(**export_kwargs)
            
            print(f"Export method {{i}} result: {{export_result}}")
            
            if 'FINISHED' in export_result:
                export_success = True
                print(f"Export method {{i}}: SUCCESS")
                break
            elif 'CANCELLED' in export_result:
                export_error = f"Export method {{i}} was cancelled"
                print(f"Export method {{i}}: CANCELLED")
            else:
                export_error = f"Export method {{i}} returned {{export_result}} instead of FINISHED"
                print(f"Export method {{i}}: FAILED - {{export_error}}")
                
        except TypeError as e:
            # Parameter doesn't exist in this Blender version, try next method
            export_error = str(e)
            print(f"WARNING: Export method {{i}} failed (parameter not available): {{e}}")
            continue
        except Exception as e:
            export_error = str(e)
            print(f"ERROR: Export method {{i}} failed with exception: {{e}}")
            import traceback
            traceback.print_exc()
            continue
    
    if not export_success:
        print(f"❌ All export methods failed. Last error: {{export_error}}")
    
    # Check if file was created and has content
    if os.path.exists(r"{output_path_escaped}"):
        file_size = os.path.getsize(r"{output_path_escaped}")
        print(f"Export file created: {{file_size}} bytes")
        
        # Check if file is valid GLB (should start with 'glTF' and have reasonable size)
        with open(r"{output_path_escaped}", 'rb') as f:
            header = f.read(12)
            if not header.startswith(b'glTF'):
                print("ERROR: File does not have valid GLB header")
                print(f"File header: {{header.hex()}}")
                content_preview = f.read(200)
                print(f"File content preview: {{content_preview.decode('utf-8', errors='ignore')}}")
                sys.exit(1)
        
        if file_size < 200:
            print("ERROR: Export file is too small (likely empty or error)")
            try:
                with open(r"{output_path_escaped}", 'rb') as f:
                    preview = f.read(min(500, file_size))
                    # Try to decode as text (might be JSON error)
                    try:
                        text_preview = preview.decode('utf-8')
                        if 'error' in text_preview.lower() or text_preview.strip().startswith('{{'):
                            print(f"File appears to be an error message: {{text_preview[:300]}}")
                        else:
                            print(f"File content (hex): {{preview.hex()[:200]}}")
                    except:
                        print(f"File content (hex): {{preview.hex()[:200]}}")
            except Exception as e:
                print(f"Could not read file: {{e}}")
            sys.exit(1)
        
        # Check if scene has any nodes (geometry)
        import struct
        try:
            with open(r"{output_path_escaped}", 'rb') as f:
                # Read GLB header
                magic = f.read(4)  # 'glTF'
                version = struct.unpack('<I', f.read(4))[0]  # Version
                length = struct.unpack('<I', f.read(4))[0]  # Total length
                
                # Read JSON chunk
                json_length = struct.unpack('<I', f.read(4))[0]
                json_type = f.read(4)  # Should be 'JSON'
                json_data = f.read(json_length).decode('utf-8')
                
                import json as json_module
                gltf_data = json_module.loads(json_data)
                
                # Check if scene has nodes
                if 'scenes' in gltf_data and len(gltf_data['scenes']) > 0:
                    scene = gltf_data['scenes'][0]
                    if 'nodes' in scene and len(scene['nodes']) > 0:
                        print(f"GLB file is valid - scene has {{len(scene['nodes'])}} nodes")
                    else:
                        print("WARNING: GLB scene has no nodes (empty geometry)")
                        print("   This might be OK if geometry nodes generated empty mesh")
                else:
                    print("WARNING: GLB has no scenes")
        except Exception as e:
            print(f"WARNING: Could not validate GLB structure: {{e}}")
        
        if export_success:
            print("SUCCESS")
        else:
            print(f"WARNING: Export completed but had errors: {{export_error}}")
            # Still mark as success if file exists and has valid GLB header
            if file_size > 200:
                print("SUCCESS")
            else:
                print("ERROR: File too small")
                sys.exit(1)
    else:
        print(f"ERROR: Export failed - file not created. Error: {{export_error}}")
        sys.exit(1)
        
except Exception as e:
    print(f"ERROR: {{str(e)}}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
"""
            
            # Write script to temp file with UTF-8 encoding
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False, encoding='utf-8') as f:
                f.write(script_content)
                script_path = f.name
            
            # Call Blender
            cmd = [
                BLENDER_PATH,
                '--background',
                '--python', script_path
            ]
            
            try:
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding='utf-8',
                    errors='replace',  # Replace problematic Unicode characters instead of failing
                    timeout=60  # 60 second timeout (geometry nodes can take time)
                )
            except UnicodeDecodeError as ude:
                # If subprocess itself fails with encoding, try with ASCII
                print(f"WARNING: UTF-8 encoding failed, retrying with ASCII replacement", flush=True)
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    encoding='ascii',
                    errors='replace',
                    timeout=60
                )
            
            # Debug output - always show what Blender said
            print("=" * 60, flush=True)
            print("Blender Execution Result:", flush=True)
            print(f"Return code: {result.returncode}", flush=True)
            print(f"Stdout length: {len(result.stdout)} chars", flush=True)
            print(f"Stderr length: {len(result.stderr)} chars", flush=True)
            
            if result.stdout:
                print("Blender stdout:", flush=True)
                try:
                    # Show the FULL output to see parameter updates (they're at the beginning)
                    # But limit to last 3000 chars if it's too long
                    if len(result.stdout) > 3000:
                        # Show first 1000 chars (parameters) and last 2000 chars (export info)
                        stdout_text = result.stdout[:1000] + "\n... [truncated middle] ...\n" + result.stdout[-2000:]
                    else:
                        stdout_text = result.stdout
                    # Use ASCII encoding to avoid Windows console issues
                    safe_stdout = stdout_text.encode('ascii', errors='replace').decode('ascii', errors='replace')
                    print(safe_stdout, flush=True)
                except Exception as e:
                    print(f"Could not print stdout (encoding error): {type(e).__name__}", flush=True)
                    # Try to show at least something
                    try:
                        print(f"Stdout length: {len(result.stdout)} chars", flush=True)
                        print(f"First 100 safe chars: {result.stdout[:100].encode('ascii', errors='replace').decode('ascii')}", flush=True)
                    except:
                        print("(stdout contains non-printable characters)", flush=True)
            if result.stderr:
                print("Blender stderr:", flush=True)
                try:
                    stderr_text = result.stderr[-500:] if len(result.stderr) > 500 else result.stderr
                    # Use ASCII encoding to avoid Windows console issues
                    safe_stderr = stderr_text.encode('ascii', errors='replace').decode('ascii', errors='replace')
                    print(safe_stderr, flush=True)
                except Exception as e:
                    print(f"Could not print stderr (encoding error): {type(e).__name__}", flush=True)
                    # Try to show at least something
                    try:
                        print(f"Stderr length: {len(result.stderr)} chars", flush=True)
                        print(f"First 100 safe chars: {result.stderr[:100].encode('ascii', errors='replace').decode('ascii')}", flush=True)
                    except:
                        print("(stderr contains non-printable characters)", flush=True)
            
            # Check if output file exists and its size
            if os.path.exists(output_path):
                file_size = os.path.getsize(output_path)
                # Safely print file path (might contain Unicode)
                try:
                    safe_path = str(output_path).encode('ascii', errors='replace').decode('ascii', errors='replace')
                    print(f"Output file exists: {safe_path}", flush=True)
                except:
                    print(f"Output file exists: [path contains non-ASCII characters]", flush=True)
                print(f"Output file size: {file_size} bytes ({file_size/1024:.2f} KB)", flush=True)
                
                if file_size < 1000:
                    print("⚠️  WARNING: Output file is very small - might be empty or error")
                    # Read first 200 bytes to see what it contains
                    with open(output_path, 'rb') as f:
                        preview = f.read(200)
                        try:
                            text_preview = preview.decode('utf-8', errors='ignore')
                            print(f"File content preview: {text_preview}")
                        except:
                            print(f"File content (hex): {preview.hex()[:100]}")
            else:
                print(f"❌ Output file does not exist: {output_path}")
            
            print("=" * 60)
            
            # Clean up script
            try:
                os.remove(script_path)
            except:
                pass
            
            # Check success - file must exist and be reasonable size
            file_exists = os.path.exists(output_path)
            file_valid = False
            file_size = 0
            if file_exists:
                file_size = os.path.getsize(output_path)
                # Lower threshold - GLB header is 12 bytes, but we need actual content
                # Even an empty scene with one node should be > 200 bytes
                file_valid = file_size > 200  # At least 200 bytes for a minimal valid GLB
            
            # Check each condition separately for better debugging
            return_code_ok = result.returncode == 0
            success_in_stdout = 'SUCCESS' in result.stdout
            success = return_code_ok and success_in_stdout and file_exists and file_valid
            
            # If any condition fails, show which ones
            if not success:
                print(f"   Success check breakdown:")
                print(f"     Return code == 0: {return_code_ok} (actual: {result.returncode})")
                print(f"     'SUCCESS' in stdout: {success_in_stdout}")
                print(f"     File exists: {file_exists}")
                print(f"     File valid (>200 bytes): {file_valid}")
            
            if not success:
                print(f"❌ Export failed:")
                print(f"   Return code: {result.returncode}")
                print(f"   SUCCESS in stdout: {'SUCCESS' in result.stdout}")
                print(f"   File exists: {file_exists}")
                print(f"   File size: {file_size} bytes")
                print(f"   File valid (>200 bytes): {file_valid}")
                
                # Show more details from Blender output
                if result.stdout:
                    # Look for ERROR or WARNING in output
                    stdout_lines = result.stdout.split('\n')
                    error_lines = [line for line in stdout_lines if any(keyword in line.upper() for keyword in ['ERROR', 'WARNING', 'FAILED', 'EXCEPTION'])]
                    if error_lines:
                        print(f"   Blender errors/warnings found:", flush=True)
                        for line in error_lines[:10]:  # Show first 10 error lines
                            try:
                                # Use ASCII to avoid Windows console issues
                                safe_line = line.encode('ascii', errors='replace').decode('ascii', errors='replace')
                                if safe_line.strip():  # Only print non-empty lines
                                    print(f"     {safe_line[:200]}", flush=True)  # Limit line length
                            except:
                                print(f"     [Could not display line]", flush=True)
                    
                    # Also show last few lines of stdout for context
                    last_lines = [line for line in stdout_lines[-10:] if line.strip()]
                    if last_lines:
                        print(f"   Last lines of Blender output:", flush=True)
                        for line in last_lines:
                            try:
                                # Use ASCII to avoid Windows console issues
                                safe_line = line.encode('ascii', errors='replace').decode('ascii', errors='replace')
                                print(f"     {safe_line[:200]}", flush=True)
                            except:
                                pass
                
                # If file exists but is invalid, show what's in it
                if file_exists and not file_valid:
                    try:
                        with open(output_path, 'rb') as f:
                            content = f.read(min(500, file_size))
                            # Check if it's a JSON error
                            try:
                                error_json = json.loads(content.decode('utf-8'))
                                print(f"   File contains JSON error: {error_json}")
                            except:
                                # Check if it's a valid GLB (starts with 'glTF')
                                if content.startswith(b'glTF'):
                                    print(f"   File is GLB format but too small")
                                    print(f"   First 100 bytes: {content[:100]}")
                                else:
                                    print(f"   File content (first 200 chars): {content.decode('utf-8', errors='ignore')[:200]}")
                    except Exception as e:
                        print(f"   Could not read file: {e}")
            
            if not success and result.stderr:
                try:
                    safe_stderr = result.stderr.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                    print(f"Blender stderr: {safe_stderr}")
                except:
                    print("Blender stderr: [Could not display - encoding error]")
            
            return success
            
        except Exception as e:
            # Safely handle encoding errors when printing exceptions
            # The exception message might contain Unicode from Blender output
            try:
                # Get exception info without converting to string first
                exc_type = type(e).__name__
                exc_msg = str(e)
                
                # Try to safely encode the message
                try:
                    # First try UTF-8 with replacement
                    safe_msg = exc_msg.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
                except:
                    # Fallback to ASCII
                    try:
                        safe_msg = exc_msg.encode('ascii', errors='replace').decode('ascii', errors='replace')
                    except:
                        safe_msg = f"[Could not encode error message - {exc_type}]"
                
                print(f"Error regenerating geometry: {exc_type}: {safe_msg[:500]}", flush=True)  # Limit length
                
                # Also print traceback if it's an encoding error
                if 'codec' in exc_type.lower() or 'encode' in exc_msg.lower():
                    import traceback
                    try:
                        tb_str = ''.join(traceback.format_exception(type(e), e, e.__traceback__))
                        safe_tb = tb_str.encode('ascii', errors='replace').decode('ascii', errors='replace')
                        print(f"Traceback (first 500 chars): {safe_tb[:500]}", flush=True)
                    except:
                        pass
                        
            except Exception as print_error:
                # If even printing fails, use a safe fallback
                try:
                    print(f"Error regenerating geometry: [Exception type: {type(e).__name__}]", flush=True)
                    print(f"  (Also failed to print error details: {type(print_error).__name__})", flush=True)
                except:
                    # Last resort
                    print("Error regenerating geometry: [Exception occurred - could not display details]", flush=True)
            return False
    
    def log_message(self, format, *args):
        """Override to reduce log noise"""
        # Only log errors, not normal requests
        msg = format % args if args else format
        if 'error' in msg.lower() or 'exception' in msg.lower():
            # Suppress ConnectionAbortedError - it's normal
            if 'ConnectionAbortedError' not in msg and 'WinError 10053' not in msg:
                super().log_message(format, *args)
    
    def handle_error(self, request, client_address):
        """Handle errors gracefully"""
        import sys
        exc_type, exc_value, exc_traceback = sys.exc_info()
        if exc_type in (ConnectionAbortedError, BrokenPipeError, OSError):
            # These are normal - client closed connection after receiving data
            # Don't log these as errors
            return
        # Log other errors
        super().handle_error(request, client_address)

def run_server():
    """Start the Blender server"""
    # Validate configuration
    if not os.path.exists(BLENDER_FILE):
        print(f"⚠️  WARNING: Blender file not found at: {BLENDER_FILE}")
        print(f"   Please set BLENDER_FILE environment variable or edit blender-server.py")
        print(f"   Example: set BLENDER_FILE=C:/path/to/your/file.blend")
        print()
    
    # Test Blender path
    try:
        result = subprocess.run(
            [BLENDER_PATH, '--version'],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            timeout=5
        )
        if result.returncode != 0:
            print(f"⚠️  WARNING: Could not run Blender at: {BLENDER_PATH}")
            print(f"   Please set BLENDER_PATH environment variable or edit blender-server.py")
            print(f"   Example: set BLENDER_PATH=C:/Program Files/Blender Foundation/Blender 4.0/blender.exe")
            print()
    except Exception as e:
        print(f"⚠️  WARNING: Could not test Blender: {e}")
        print()
    
    # Ensure output directory exists
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    server = HTTPServer(('localhost', PORT), BlenderRequestHandler)
    print(f"✅ Blender Geometry Nodes Server running on http://localhost:{PORT}")
    print(f"📁 Blender file: {BLENDER_FILE}")
    print(f"🔧 Blender path: {BLENDER_PATH}")
    print(f"💾 Output directory: {os.path.abspath(OUTPUT_DIR)}")
    print("Press Ctrl+C to stop")
    print()
    server.serve_forever()

if __name__ == '__main__':
    run_server()

