/**
 * Blender Geometry Nodes Service
 * Connects Three.js to Blender to regenerate geometry using actual geometry nodes
 */

const BLENDER_SERVER_URL = 'http://localhost:8765';  // Python server for GLB generation
const BLENDER_REALTIME_URL = 'http://localhost:8766';  // Blender addon server for real-time updates

class BlenderGeometryService {
    constructor(serverUrl = BLENDER_SERVER_URL) {
        this.serverUrl = serverUrl;
        this.realtimeUrl = BLENDER_REALTIME_URL;
        this.isAvailable = false;
        this.isRealtimeAvailable = false;
        this.checkServer();
        this.checkRealtimeServer();
        // Periodically check for real-time server (in case Blender is started later)
        setInterval(() => {
            if (!this.isRealtimeAvailable) {
                this.checkRealtimeServer();
            }
        }, 5000); // Check every 5 seconds
    }

    async checkServer() {
        try {
            // Try GET first (health check) - faster and more reliable
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 5000); // 5 second timeout
            
            const response = await fetch(this.serverUrl, {
                method: 'GET',
                mode: 'cors',
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            this.isAvailable = response.ok;
            
            if (this.isAvailable) {
                console.log('✅ Blender Geometry Nodes server is available');
                // Trigger status update
                if (this.onStatusChange) {
                    this.onStatusChange(true);
                }
            } else {
                this.isAvailable = false;
                if (this.onStatusChange) {
                    this.onStatusChange(false);
                }
            }
        } catch (error) {
            if (error.name !== 'AbortError') {
                console.warn('⚠️ Blender server not available. Using fallback mode.');
            }
            this.isAvailable = false;
            if (this.onStatusChange) {
                this.onStatusChange(false);
            }
        }
    }

    async checkRealtimeServer() {
        try {
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 2000); // 2 second timeout
            
            const response = await fetch(this.realtimeUrl, {
                method: 'GET',
                mode: 'cors',
                signal: controller.signal
            });
            
            clearTimeout(timeoutId);
            this.isRealtimeAvailable = response.ok;
            
            if (this.isRealtimeAvailable) {
                console.log('✅ Blender real-time update server is available (port 8766)');
                console.log('   Real-time updates will be sent to Blender when you change parameters');
                console.log('   Viewport streaming available at http://localhost:8766/viewport');
            } else {
                console.log('ℹ️  Blender real-time server not available (port 8766)');
                console.log('   Make sure Blender addon is running');
            }
        } catch (error) {
            // Real-time server is optional, but show info message
            this.isRealtimeAvailable = false;
            console.log('ℹ️  Blender real-time server not available (port 8766)');
            console.log('   This is optional - real-time updates require Blender addon to be running');
        }
    }

    /**
     * Send real-time parameter updates to Blender (if addon is running)
     * @param {Object} params - Parameter values
     * @returns {Promise<boolean>} Success status
     */
    async updateRealtime(params) {
        if (!this.isRealtimeAvailable) {
            return false;  // Real-time server not available, silently fail
        }

        try {
            const response = await fetch(this.realtimeUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    params: params
                })
            });

            if (response.ok) {
                const data = await response.json();
                if (data.success) {
                    console.log('✅ Real-time update sent to Blender successfully');
                    return true;
                } else {
                    console.error('❌ Blender real-time update failed:', data.error || 'Unknown error');
                    if (data.traceback) {
                        console.error('Blender traceback:', data.traceback);
                    }
                    return false;
                }
            } else {
                // Get error details from response
                let errorText = '';
                try {
                    const errorData = await response.json();
                    errorText = errorData.error || JSON.stringify(errorData);
                    if (errorData.traceback) {
                        console.error('Blender error traceback:', errorData.traceback);
                    }
                } catch (e) {
                    errorText = await response.text();
                }
                console.error(`❌ Blender real-time update failed: HTTP ${response.status}`);
                console.error('Error details:', errorText);
                return false;
            }
        } catch (error) {
            // Real-time updates are optional, don't log errors
            return false;
        }
    }
    
    // Callback for status changes
    onStatusChange = null;

    /**
     * Get available parameters from Blender file
     * @returns {Promise<Object>} Parameters object with types and default values
     */
    async getParameters() {
        if (!this.isAvailable) {
            throw new Error('Blender server is not available');
        }

        try {
            const response = await fetch(`${this.serverUrl}/parameters`, {
                method: 'GET',
                mode: 'cors'
            });

            if (!response.ok) {
                const errorText = await response.text();
                console.error('Server error response:', errorText);
                throw new Error(`Server error: ${response.status} - ${errorText}`);
            }

            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Failed to get parameters');
            }
            
            console.log(`✅ Retrieved ${Object.keys(data.parameters).length} parameters from Blender file`);
            return data.parameters;
        } catch (error) {
            console.error('Error getting parameters:', error);
            throw error;
        }
    }

    /**
     * Regenerate geometry using Blender geometry nodes
     * @param {Object} params - Parameter values
     * @returns {Promise<string>} Filename of the generated GLB file
     */
    async regenerateGeometry(params) {
        if (!this.isAvailable) {
            throw new Error('Blender server is not available');
        }

        try {
            const response = await fetch(this.serverUrl, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    params: params
                })
            });

            if (!response.ok) {
                const errorText = await response.text();
                console.error('Server error response:', errorText);
                throw new Error(`Server error: ${response.status} - ${errorText}`);
            }

            const data = await response.json();
            
            if (!data.success) {
                throw new Error(data.error || 'Failed to regenerate geometry');
            }
            
            console.log(`✅ Geometry regenerated: ${data.filename} (${data.sizeKB} KB)`);
            return data.filename;
        } catch (error) {
            console.error('Error regenerating geometry:', error);
            throw error;
        }
    }

    /**
     * Load regenerated geometry from generated folder
     * @param {string} filename - Filename of the GLB file
     * @param {GLTFLoader} loader - Three.js GLTF loader
     * @returns {Promise<THREE.Group>} Loaded scene
     */
    async loadRegeneratedGeometry(filename, loader) {
        return new Promise((resolve, reject) => {
            if (!filename) {
                reject(new Error('No filename provided'));
                return;
            }
            
            // Load from generated folder
            const url = `/generated/${filename}`;
            console.log(`Loading GLB from: ${url}`);

            // Add timestamp to prevent caching
            const cacheBuster = `?t=${Date.now()}`;
            const fullUrl = url + cacheBuster;
            
            loader.load(
                fullUrl,
                (gltf) => {
                    console.log('GLB loaded successfully, scene has', gltf.scene.children.length, 'children');
                    resolve(gltf.scene);
                },
                (progress) => {
                    if (progress.lengthComputable) {
                        const percent = (progress.loaded / progress.total * 100).toFixed(1);
                        console.log(`Loading progress: ${percent}%`);
                    }
                },
                (error) => {
                    console.error('Error loading GLB:', error);
                    reject(error);
                }
            );
        });
    }
}

// Export singleton instance
export const blenderGeometryService = new BlenderGeometryService();

