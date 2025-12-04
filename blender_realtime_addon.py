"""
Blender Real-time Geometry Nodes Update Addon
This addon runs a server inside Blender to receive parameter updates from Three.js
and updates geometry nodes in real-time.

Installation:
1. In Blender, go to Edit > Preferences > Add-ons
2. Click "Install..." and select this file
3. Enable the addon
4. Click "Start Server" button in the 3D Viewport sidebar (N key)
"""

bl_info = {
    "name": "Real-time Geometry Nodes Updater",
    "author": "Your Name",
    "version": (1, 0, 0),
    "blender": (4, 5, 0),
    "location": "View3D > Sidebar > Real-time Update",
    "description": "Receives parameter updates from Three.js and updates geometry nodes in real-time",
    "category": "Development",
}

import bpy
import threading
import json
import socketserver
from socketserver import ThreadingMixIn
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import io
import time

# Global server instance
server_thread = None
server_instance = None
SERVER_PORT = 8766  # Different port from the Python server

# Viewport capture state (module-level, not on bpy.app)
_viewport_frame_buffer = None  # Latest captured frame (JPEG bytes)
_viewport_capture_active = False  # Whether viewport streaming is active
_viewport_capture_timer_registered = False

# Global flag to trigger viewport redraw
_viewport_needs_redraw = False

class BlenderUpdateHandler(BaseHTTPRequestHandler):
    """Handle HTTP requests from Three.js to update geometry nodes"""
    
    def log_message(self, format, *args):
        """Override to use Blender's print instead of stderr"""
        message = format % args
        print(f"[Blender Server] {message}", flush=True)
    
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Content-Length', '0')
        self.end_headers()
    
    def do_GET(self):
        """Handle health check and viewport stream requests"""
        # Check if requesting viewport stream
        if self.path == '/viewport' or self.path == '/viewport/':
            self.handle_viewport_stream()
            return
        
        # Health check
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        response_data = {
            'status': 'running',
            'blender_version': bpy.app.version_string
        }
        self.wfile.write(json.dumps(response_data).encode())
    
    def handle_viewport_stream(self):
        """Stream Blender viewport as MJPEG"""
        global _viewport_capture_active
        
        try:
            # Activate viewport capture
            _viewport_capture_active = True
            start_viewport_capture_timer()
            
            # Set up MJPEG stream headers
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=--frame')
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            
            print("[Blender Server] Starting viewport stream...", flush=True)
            
            # Stream frames from buffer
            frame_count = 0
            last_frame_hash = None
            no_frame_count = 0
            
            while True:
                try:
                    # Get latest frame from buffer (captured in main thread)
                    global _viewport_frame_buffer
                    frame_data = _viewport_frame_buffer
                    
                    if frame_data:
                        # Use hash to compare frames (faster than byte comparison)
                        import hashlib
                        frame_hash = hashlib.md5(frame_data).hexdigest()
                        
                        # Always send frame for continuous streaming (even if same)
                        # This keeps the stream alive and ensures browser doesn't timeout
                        if frame_hash != last_frame_hash or last_frame_hash is None or frame_count % 10 == 0:
                            # Send frame (send every 10th frame even if same to keep stream alive)
                            try:
                                frame_boundary = b'\r\n--frame\r\n'
                                frame_header = b'Content-Type: image/jpeg\r\nContent-Length: ' + str(len(frame_data)).encode() + b'\r\n\r\n'
                                
                                self.wfile.write(frame_boundary)
                                self.wfile.write(frame_header)
                                self.wfile.write(frame_data)
                                self.wfile.flush()
                                
                                frame_count += 1
                                last_frame_hash = frame_hash
                                no_frame_count = 0
                                
                                if frame_count % 30 == 0:
                                    print(f"[Blender Server] Streamed {frame_count} frames", flush=True)
                            except (BrokenPipeError, ConnectionResetError, OSError) as e:
                                # Client disconnected during write
                                raise e
                        else:
                            # Same frame, but still count as activity
                            no_frame_count = 0
                            frame_count += 1  # Count even if not sent
                    else:
                        no_frame_count += 1
                        if no_frame_count == 1:
                            print("[Blender Server] Waiting for viewport frames...", flush=True)
                        elif no_frame_count > 200:
                            # No frames for 20 seconds, something is wrong
                            print("[Blender Server] No viewport frames received for 20 seconds, stopping stream", flush=True)
                            break
                    
                    # Frame rate: ~10 FPS
                    time.sleep(0.1)
                    
                except (BrokenPipeError, ConnectionResetError, OSError):
                    # Client disconnected
                    print("[Blender Server] Viewport stream client disconnected", flush=True)
                    break
                except Exception as e:
                    print(f"[Blender Server] Error in viewport stream: {e}", flush=True)
                    time.sleep(0.5)
        except Exception as e:
            print(f"[Blender Server] Viewport stream error: {e}", flush=True)
        finally:
            # Deactivate viewport capture when stream ends
            _viewport_capture_active = False

    def do_POST(self):
        """Handle POST requests to update geometry nodes"""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            params = data.get('params', {})
            
            print(f"[Blender Server] Received update request with {len(params)} parameters", flush=True)
            
            # Update geometry nodes
            success, error_msg = self.update_geometry_nodes(params)
            
            response_data = {
                'success': success,
                'message': 'Geometry nodes updated successfully' if success else f'Failed to update: {error_msg}'
            }
            
            if error_msg:
                response_data['error'] = error_msg
            
            self.send_response(200 if success else 500)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode())
            
        except Exception as e:
            import traceback
            error_msg = str(e)
            error_traceback = traceback.format_exc()
            print(f"[Blender Server] Exception in do_POST: {error_msg}")
            print(f"[Blender Server] Traceback:\n{error_traceback}")
            response_data = {
                'success': False,
                'error': error_msg,
                'traceback': error_traceback
            }
            self.send_response(500)
            
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(response_data).encode())
    
    def update_geometry_nodes(self, params):
        """Update geometry nodes modifier inputs with new parameters
        Returns: (success: bool, error_msg: str)
        """
        print("[Blender Server] update_geometry_nodes called", flush=True)
        try:
            # Get active object - use view_layer.objects.active instead of context.active_object
            # This works in background threads
            print("[Blender Server] Getting active object...", flush=True)
            obj = None
            
            try:
                # Try context.active_object first (works in main thread)
                obj = bpy.context.active_object
            except AttributeError:
                # Fallback to view_layer.objects.active (works in background threads)
                try:
                    obj = bpy.context.view_layer.objects.active
                except AttributeError:
                    # Last resort: find first object with geometry nodes
                    print("[Blender Server] No active object in context, searching for object with geometry nodes...", flush=True)
                    obj = None
                    for o in bpy.data.objects:
                        if o.type == 'MESH':
                            for mod in o.modifiers:
                                if mod.type == 'NODES' and mod.node_group:
                                    obj = o
                                    print(f"[Blender Server] Found object with geometry nodes: {obj.name}", flush=True)
                                    break
                            if obj:
                                break
            
            print(f"[Blender Server] Active object: {obj.name if obj else 'None'}", flush=True)
            if obj is None:
                error_msg = "No active object selected in Blender. Please select the object with geometry nodes."
                print(f"[Blender Server] ERROR: {error_msg}")
                return (False, error_msg)
            
            # Find geometry nodes modifier
            print(f"[Blender Server] Looking for geometry nodes modifier on object '{obj.name}'...", flush=True)
            print(f"[Blender Server] Object has {len(obj.modifiers)} modifiers", flush=True)
            geometry_nodes_mod = None
            for mod in obj.modifiers:
                print(f"[Blender Server] Checking modifier: {mod.name} (type: {mod.type})", flush=True)
                if mod.type == 'NODES' and mod.node_group:
                    geometry_nodes_mod = mod
                    print(f"[Blender Server] Found geometry nodes modifier: {mod.name}", flush=True)
                    break
            
            if geometry_nodes_mod is None:
                mod_names = [m.name for m in obj.modifiers]
                error_msg = f"No geometry nodes modifier found on object '{obj.name}'. Available modifiers: {mod_names}"
                print(f"[Blender Server] ERROR: {error_msg}")
                return (False, error_msg)
            
            print(f"[Blender Server] Found modifier: {geometry_nodes_mod.name}")
            
            # Update custom properties first
            print(f"[Blender Server] Updating {len(params)} parameters...")
            for key, value in params.items():
                if key != 'name':
                    try:
                        obj[key] = value
                        print(f"[Blender Server] Updated custom property: {key} = {value}")
                    except Exception as e:
                        print(f"[Blender Server] Warning: Could not set custom property {key}: {e}")
                        # Continue with other properties
            
            # Update geometry node inputs
            node_group = geometry_nodes_mod.node_group
            updated_count = 0
            
            # Get input items from interface (Blender 4.5+)
            if hasattr(node_group, 'interface'):
                for item in node_group.interface.items_tree:
                    if item.item_type == 'SOCKET' and item.in_out == 'INPUT':
                        input_name = item.name
                        if input_name == 'Geometry':
                            continue
                        
                        # Try to match parameter
                        param_key = None
                        for key in params.keys():
                            if key.lower() == input_name.lower() or key == input_name:
                                param_key = key
                                break
                        
                        if param_key:
                            param_value = params[param_key]
                            
                            # Try multiple methods to set the input
                            success = False
                            
                            # Method 1: Try via modifier input index (THIS IS THE CORRECT WAY - triggers recalculation)
                            try:
                                # Find the index of this input
                                input_idx = None
                                for idx, test_item in enumerate(node_group.interface.items_tree):
                                    if test_item.item_type == 'SOCKET' and test_item.in_out == 'INPUT':
                                        if test_item.name == input_name:
                                            input_idx = idx
                                            break
                                
                                if input_idx is not None:
                                    # In Blender 4.5, modifier inputs use "Socket_#" not "Input_#"
                                    # Try both formats
                                    socket_key = f"Socket_{input_idx}"
                                    input_key = f"Input_{input_idx}"
                                    
                                    print(f"[Blender Server] Trying Method 1: {input_name} -> {socket_key} (index {input_idx})", flush=True)
                                    
                                    # Try Socket_# first (Blender 4.5 format)
                                    try:
                                        old_value = geometry_nodes_mod[socket_key]
                                        # Handle enum types (Menu) - they need string values
                                        if item.item_type == 'SOCKET' and hasattr(item, 'socket_type') and 'ENUM' in str(item.socket_type):
                                            # For enum types, convert to string if needed
                                            if isinstance(param_value, int) and hasattr(item, 'enum_items'):
                                                # Try to get enum item name from index
                                                try:
                                                    enum_items = item.enum_items
                                                    if param_value < len(enum_items):
                                                        param_value = enum_items[param_value].identifier
                                                except:
                                                    pass
                                        geometry_nodes_mod[socket_key] = param_value
                                        # Mark object data for update (modifier doesn't have update_tag)
                                        # In Blender 4.5+, refresh expects a set of tags
                                        obj.update_tag(refresh={'DATA'})
                                        # Verify it was set
                                        new_value = geometry_nodes_mod[socket_key]
                                        print(f"[Blender Server] ✅ Set {input_name} ({socket_key}): {old_value} -> {new_value}", flush=True)
                                        success = True
                                        updated_count += 1
                                    except KeyError:
                                        # Fallback to Input_# (older format)
                                        try:
                                            old_value = geometry_nodes_mod[input_key]
                                            # Handle enum types for older format too
                                            if item.item_type == 'SOCKET' and hasattr(item, 'socket_type') and 'ENUM' in str(item.socket_type):
                                                if isinstance(param_value, int) and hasattr(item, 'enum_items'):
                                                    try:
                                                        enum_items = item.enum_items
                                                        if param_value < len(enum_items):
                                                            param_value = enum_items[param_value].identifier
                                                    except:
                                                        pass
                                            geometry_nodes_mod[input_key] = param_value
                                            obj.update_tag(refresh={'DATA'})
                                            new_value = geometry_nodes_mod[input_key]
                                            print(f"[Blender Server] ✅ Set {input_name} ({input_key}): {old_value} -> {new_value}", flush=True)
                                            success = True
                                            updated_count += 1
                                        except KeyError:
                                            print(f"[Blender Server] Method 1: Neither {socket_key} nor {input_key} found", flush=True)
                                else:
                                    print(f"[Blender Server] Method 1: Could not find index for {input_name}", flush=True)
                            except KeyError as e:
                                print(f"[Blender Server] Method 1 failed (KeyError) for {input_name}: {e}", flush=True)
                                print(f"[Blender Server] Available modifier keys: {list(geometry_nodes_mod.keys())[:10]}...", flush=True)
                            except Exception as e:
                                print(f"[Blender Server] Method 1 failed for {input_name}: {type(e).__name__}: {e}", flush=True)
                            
                            # Method 2: Try via interface item default_value (doesn't trigger recalculation, but we'll force it)
                            if not success:
                                try:
                                    old_value = item.default_value
                                    # Handle enum types - they need string identifiers, not integers
                                    if hasattr(item, 'socket_type') and 'ENUM' in str(item.socket_type):
                                        if isinstance(param_value, int) and hasattr(item, 'enum_items'):
                                            try:
                                                enum_items = item.enum_items
                                                if param_value < len(enum_items):
                                                    param_value = enum_items[param_value].identifier
                                            except:
                                                pass
                                    item.default_value = param_value
                                    obj.update_tag(refresh={'DATA'})
                                    print(f"[Blender Server] ⚠️ Set {input_name} (via interface): {old_value} -> {param_value} (will force update)", flush=True)
                                    success = True
                                    updated_count += 1
                                    # Note: This method doesn't trigger recalculation automatically
                                except Exception as e:
                                    print(f"[Blender Server] Method 2 failed for {input_name}: {e}", flush=True)
                            
                            # Method 3: Try via Group Input node
                            if not success:
                                try:
                                    for node in node_group.nodes:
                                        if node.type == 'GROUP_INPUT':
                                            for output in node.outputs:
                                                if output.name == input_name:
                                                    old_value = output.default_value
                                                    output.default_value = param_value
                                                    print(f"[Blender Server] ✅ Set {input_name} (via Group Input): {old_value} -> {param_value}", flush=True)
                                                    success = True
                                                    updated_count += 1
                                                    break
                                except Exception as e:
                                    pass
            
            # CRITICAL: Force dependency graph update to recalculate geometry
            print(f"[Blender Server] Forcing dependency graph update...", flush=True)
            try:
                # Mark object as needing update (modifier doesn't have update_tag)
                # In Blender 4.5+, refresh expects a set of tags
                obj.update_tag(refresh={'DATA', 'GEOMETRY'})
                
                # Update view layer multiple times
                for i in range(3):
                    bpy.context.view_layer.update()
                
                # Get and update dependency graph
                depsgraph = bpy.context.evaluated_depsgraph_get()
                depsgraph.update()
                
                # Force evaluation of the object (this triggers geometry nodes)
                obj_eval = obj.evaluated_get(depsgraph)
                
                # Force another update after evaluation
                bpy.context.view_layer.update()
                depsgraph.update()
                
                # Access mesh data to force full evaluation
                if obj_eval and hasattr(obj_eval, 'data'):
                    try:
                        mesh_data = obj_eval.data
                        if hasattr(mesh_data, 'vertices'):
                            vertex_count = len(mesh_data.vertices)
                            print(f"[Blender Server] Evaluated geometry has {vertex_count} vertices", flush=True)
                            # Access first vertex to force full mesh evaluation
                            if vertex_count > 0:
                                _ = mesh_data.vertices[0].co
                    except Exception as e:
                        print(f"[Blender Server] Could not access mesh data: {e}", flush=True)
                
                print(f"[Blender Server] Dependency graph updated", flush=True)
            except Exception as e:
                print(f"[Blender Server] Warning: Could not update dependency graph: {e}", flush=True)
                import traceback
                traceback.print_exc()
            
            print(f"[Blender Server] Updated {updated_count} geometry node inputs", flush=True)
            
            if updated_count == 0:
                error_msg = "No geometry node inputs were updated. Check if parameter names match input names."
                print(f"[Blender Server] WARNING: {error_msg}")
                print(f"[Blender Server] Available inputs: {[item.name for item in node_group.interface.items_tree if item.item_type == 'SOCKET' and item.in_out == 'INPUT']}")
                print(f"[Blender Server] Received params: {list(params.keys())}")
                # Still return True - custom properties were updated
                return (True, None)
            
            # Trigger viewport redraw using timer (works from background threads)
            # This schedules a redraw in the main thread
            def redraw_viewport_timer():
                """Timer callback to redraw viewport in main thread"""
                try:
                    # Redraw all 3D viewports
                    for window in bpy.context.window_manager.windows:
                        for area in window.screen.areas:
                            if area.type == 'VIEW_3D':
                                area.tag_redraw()
                    print(f"[Blender Server] Viewport redraw triggered via timer", flush=True)
                except Exception as e:
                    print(f"[Blender Server] Could not redraw viewport: {e}", flush=True)
                return None  # Don't repeat timer
            
            # Register timer to redraw in main thread (non-blocking, runs once)
            bpy.app.timers.register(redraw_viewport_timer, first_interval=0.01)
            
            return (True, None)
            
        except Exception as e:
             import traceback
             error_msg = str(e)
             error_traceback = traceback.format_exc()
             print(f"[Blender Server] ERROR updating geometry nodes: {error_msg}", flush=True)
             print(f"[Blender Server] Traceback:\n{error_traceback}", flush=True)
             return (False, f"{error_msg}\n\nTraceback:\n{error_traceback}")


def start_viewport_capture_timer():
    """Start the persistent timer for viewport capture in main thread"""
    global _viewport_capture_timer_registered
    
    if _viewport_capture_timer_registered:
        return
    
    def capture_viewport_frame():
        """Capture viewport frame in main thread - called by timer"""
        global _viewport_frame_buffer, _viewport_capture_active
        
        if not _viewport_capture_active:
            return None  # Stop timer if not active
        
        try:
            frame_data = capture_viewport_in_main_thread()
            if frame_data:
                _viewport_frame_buffer = frame_data
            else:
                # Log first few failures to debug
                if not hasattr(capture_viewport_frame, '_fail_count'):
                    capture_viewport_frame._fail_count = 0
                capture_viewport_frame._fail_count += 1
                if capture_viewport_frame._fail_count <= 3:
                    print(f"[Blender Server] Viewport capture returned None (attempt {capture_viewport_frame._fail_count})", flush=True)
        except Exception as e:
            # Log first few errors to debug
            if not hasattr(capture_viewport_frame, '_error_count'):
                capture_viewport_frame._error_count = 0
            capture_viewport_frame._error_count += 1
            if capture_viewport_frame._error_count <= 3:
                print(f"[Blender Server] Viewport capture error: {e}", flush=True)
        
        return 0.1  # Continue capturing at ~10 FPS
    
    # Register persistent timer
    bpy.app.timers.register(capture_viewport_frame, persistent=True)
    _viewport_capture_timer_registered = True
    print("[Blender Server] Viewport capture timer started", flush=True)

def capture_viewport_in_main_thread():
    """Capture viewport in main thread - this function runs in main thread via timer"""
    try:
        # Find a 3D viewport
        viewport_area = None
        viewport_region = None
        viewport_window = None
        
        for window in bpy.context.window_manager.windows:
            for area in window.screen.areas:
                if area.type == 'VIEW_3D':
                    viewport_area = area
                    viewport_window = window
                    for region in area.regions:
                        if region.type == 'WINDOW':
                            viewport_region = region
                            break
                    break
            if viewport_area:
                break
        
        if not viewport_area:
            if not hasattr(capture_viewport_in_main_thread, '_no_viewport_logged'):
                print("[Blender Server] No VIEW_3D area found", flush=True)
                capture_viewport_in_main_thread._no_viewport_logged = True
            return None
        
        if not viewport_region:
            if not hasattr(capture_viewport_in_main_thread, '_no_region_logged'):
                print("[Blender Server] No WINDOW region found in viewport", flush=True)
                capture_viewport_in_main_thread._no_region_logged = True
            return None
        
        if not viewport_window:
            if not hasattr(capture_viewport_in_main_thread, '_no_window_logged'):
                print("[Blender Server] No window found for viewport", flush=True)
                capture_viewport_in_main_thread._no_window_logged = True
            return None
        
        # Get viewport dimensions
        width = viewport_region.width
        height = viewport_region.height
        
        if width <= 0 or height <= 0:
            if not hasattr(capture_viewport_in_main_thread, '_invalid_size_logged'):
                print(f"[Blender Server] Invalid viewport size: {width}x{height}", flush=True)
                capture_viewport_in_main_thread._invalid_size_logged = True
            return None
        
        # Use screenshot method (works in main thread)
        import tempfile
        import os
        
        temp_file = tempfile.NamedTemporaryFile(suffix='.jpg', delete=False)
        temp_path = temp_file.name
        temp_file.close()
        
        try:
            with bpy.context.temp_override(
                window=viewport_window,
                area=viewport_area,
                region=viewport_region,
                screen=viewport_window.screen
            ):
                # In Blender 4.5+, screenshot operator changed
                # Try without full parameter first, then with check_existing=False
                try:
                    # Method 1: Just filepath (captures current area from context)
                    bpy.ops.screen.screenshot(filepath=temp_path, check_existing=False)
                except TypeError:
                    # Method 2: Try with area parameter if available
                    try:
                        bpy.ops.screen.screenshot(filepath=temp_path, area=viewport_area, check_existing=False)
                    except TypeError:
                        # Method 3: Try minimal parameters
                        bpy.ops.screen.screenshot(filepath=temp_path)
            
            # Read the file
            if os.path.exists(temp_path):
                file_size = os.path.getsize(temp_path)
                if file_size > 0:
                    with open(temp_path, 'rb') as f:
                        data = f.read()
                    os.unlink(temp_path)
                    if not hasattr(capture_viewport_in_main_thread, '_success_logged'):
                        print(f"[Blender Server] Successfully captured viewport frame ({file_size} bytes)", flush=True)
                        capture_viewport_in_main_thread._success_logged = True
                    return data
                else:
                    if not hasattr(capture_viewport_in_main_thread, '_empty_file_logged'):
                        print("[Blender Server] Screenshot file is empty", flush=True)
                        capture_viewport_in_main_thread._empty_file_logged = True
                    os.unlink(temp_path)
                    return None
            else:
                if not hasattr(capture_viewport_in_main_thread, '_no_file_logged'):
                    print("[Blender Server] Screenshot file was not created", flush=True)
                    capture_viewport_in_main_thread._no_file_logged = True
                return None
                
        except Exception as e:
            # Log first error to debug
            if not hasattr(capture_viewport_in_main_thread, '_screenshot_error_logged'):
                print(f"[Blender Server] Screenshot error: {e}", flush=True)
                import traceback
                traceback.print_exc()
                capture_viewport_in_main_thread._screenshot_error_logged = True
            # Clean up on error
            try:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
            except:
                pass
            return None
                    
    except Exception as e:
        if not hasattr(capture_viewport_in_main_thread, '_general_error_logged'):
            print(f"[Blender Server] General capture error: {e}", flush=True)
            import traceback
            traceback.print_exc()
            capture_viewport_in_main_thread._general_error_logged = True
        return None


class ThreadedTCPServer(ThreadingMixIn, socketserver.TCPServer):
    """Threaded TCP server to handle multiple requests concurrently"""
    allow_reuse_address = True
    daemon_threads = True

def run_server():
    """Run the HTTP server in a separate thread"""
    global server_instance
    try:
        server_instance = ThreadedTCPServer(("localhost", SERVER_PORT), BlenderUpdateHandler)
        print(f"[Blender Addon] Server started on port {SERVER_PORT} (threaded)", flush=True)
        server_instance.serve_forever()
    except Exception as e:
        print(f"[Blender Addon] Server error: {e}", flush=True)


class StartServerOperator(bpy.types.Operator):
    """Operator to start the server"""
    bl_idname = "blender_realtime.start_server"
    bl_label = "Start Server"
    bl_description = "Start the real-time update server"
    
    def execute(self, context):
        global server_thread, server_instance
        
        if server_instance is not None:
            self.report({'WARNING'}, "Server is already running")
            return {'CANCELLED'}
        
        server_thread = threading.Thread(target=run_server, daemon=True)
        server_thread.start()
        self.report({'INFO'}, f"Server started on port {SERVER_PORT}")
        return {'FINISHED'}


class StopServerOperator(bpy.types.Operator):
    """Operator to stop the server"""
    bl_idname = "blender_realtime.stop_server"
    bl_label = "Stop Server"
    bl_description = "Stop the real-time update server"
    
    def execute(self, context):
        global server_instance, server_thread, _viewport_capture_active
        
        if server_instance is None:
            self.report({'WARNING'}, "Server is not running")
            return {'CANCELLED'}
        
        _viewport_capture_active = False
        server_instance.shutdown()
        server_instance = None
        self.report({'INFO'}, "Server stopped")
        return {'FINISHED'}


class RealtimePanel(bpy.types.Panel):
    """Panel in the 3D Viewport sidebar"""
    bl_label = "Real-time Update"
    bl_idname = "VIEW3D_PT_realtime_update"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Real-time"
    
    def draw(self, context):
        layout = self.layout
        global server_instance
        
        if server_instance is None:
            layout.operator("blender_realtime.start_server", icon='PLAY')
            layout.label(text="Server is not running", icon='INFO')
        else:
            layout.operator("blender_realtime.stop_server", icon='X')
            layout.label(text=f"Server running on port {SERVER_PORT}", icon='CHECKMARK')
            layout.separator()
            layout.label(text="Instructions:")
            layout.label(text="1. Select object with geometry nodes")
            layout.label(text="2. Change parameters in Three.js")
            layout.label(text="3. Viewport updates in real-time!")


def register():
    bpy.utils.register_class(StartServerOperator)
    bpy.utils.register_class(StopServerOperator)
    bpy.utils.register_class(RealtimePanel)
    print("[Blender Addon] Real-time Geometry Nodes Updater registered")


def unregister():
    global server_instance, _viewport_capture_active
    _viewport_capture_active = False
    if server_instance:
        server_instance.shutdown()
    bpy.utils.unregister_class(StartServerOperator)
    bpy.utils.unregister_class(StopServerOperator)
    bpy.utils.unregister_class(RealtimePanel)
    print("[Blender Addon] Real-time Geometry Nodes Updater unregistered")


if __name__ == "__main__":
    register()
