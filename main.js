import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RGBELoader } from 'three/examples/jsm/loaders/RGBELoader.js';
import { blenderGeometryService } from './blender-geometry-service.js';

// Scene setup
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x1a1a1a);

const camera = new THREE.PerspectiveCamera(
    75,
    window.innerWidth / window.innerHeight,
    0.1,
    1000
);
camera.position.set(5, 5, 5);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
document.getElementById('canvas-container').appendChild(renderer.domElement);

// PMREM Generator for environment maps
const pmremGenerator = new THREE.PMREMGenerator(renderer);
pmremGenerator.compileEquirectangularShader();

// Controls
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.05;

// Lighting setup
const lights = {
    ambient: new THREE.AmbientLight(0xffffff, 0.6),
    directional: new THREE.DirectionalLight(0xffffff, 1.0),
    hemisphere: new THREE.HemisphereLight(0xffffff, 0x444444, 0.5),
    point: new THREE.PointLight(0x4CAF50, 1.0, 100),
    spot: new THREE.SpotLight(0xffffff, 1.0, 100, Math.PI / 6, 0.3, 1)
};

// Ambient light (base illumination)
scene.add(lights.ambient);

// Directional light (main light, sun-like)
lights.directional.position.set(10, 10, 5);
lights.directional.castShadow = true;
lights.directional.shadow.mapSize.width = 2048;
lights.directional.shadow.mapSize.height = 2048;
lights.directional.shadow.camera.near = 0.5;
lights.directional.shadow.camera.far = 50;
lights.directional.shadow.camera.left = -20;
lights.directional.shadow.camera.right = 20;
lights.directional.shadow.camera.top = 20;
lights.directional.shadow.camera.bottom = -20;
scene.add(lights.directional);

// Hemisphere light (sky/ground ambient)
lights.hemisphere.position.set(0, 10, 0);
scene.add(lights.hemisphere);

// Point light (accent light)
lights.point.position.set(-5, 5, -5);
lights.point.castShadow = true;
lights.point.shadow.mapSize.width = 1024;
lights.point.shadow.mapSize.height = 1024;
scene.add(lights.point);

// Spot light (focused light)
lights.spot.position.set(0, 10, 0);
lights.spot.target.position.set(0, 0, 0);
lights.spot.castShadow = true;
lights.spot.shadow.mapSize.width = 1024;
lights.spot.shadow.mapSize.height = 1024;
scene.add(lights.spot);
scene.add(lights.spot.target);

// Light helpers (optional - can be toggled)
const lightHelpers = {
    directional: new THREE.DirectionalLightHelper(lights.directional, 2),
    point: new THREE.PointLightHelper(lights.point, 1),
    spot: new THREE.SpotLightHelper(lights.spot),
    hemisphere: new THREE.HemisphereLightHelper(lights.hemisphere, 2)
};

// Add helpers to scene (hidden by default)
Object.values(lightHelpers).forEach(helper => {
    helper.visible = false;
    scene.add(helper);
});

// HDRI Environment Setup
const rgbeLoader = new RGBELoader();
let currentHDRI = null;

// Default HDRI - using a free HDRI from Poly Haven
// You can replace this URL with your own HDRI file or use a local file
const defaultHDRIUrl = 'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/1k/studio_small_09_1k.hdr';

// Function to load HDRI
function loadHDRI(url) {
    // If URL is a string and starts with http, it's a remote URL
    // Otherwise, it's a local file blob URL
    rgbeLoader.load(
        url,
        (texture) => {
            // Convert HDR texture to PMREM (Pre-filtered Mipmapped Radiance Environment Map)
            const envMap = pmremGenerator.fromEquirectangular(texture).texture;
            envMap.mapping = THREE.EquirectangularReflectionMapping;
            
            // Set as scene environment
            scene.environment = envMap;
            scene.background = envMap;
            
            // Dispose old HDRI if exists
            if (currentHDRI) {
                currentHDRI.dispose();
            }
            currentHDRI = texture;
            
            console.log('HDRI loaded successfully');
            
            // Update materials to use environment map
            updateMaterialsForEnvironment();
        },
        undefined,
        (error) => {
            console.error('Error loading HDRI:', error);
            console.log('Using fallback environment');
            // Fallback: Create a simple procedural environment
            createFallbackEnvironment();
        }
    );
}

// Update all materials to use environment map
function updateMaterialsForEnvironment() {
    scene.traverse((object) => {
        if (object.isMesh && object.material) {
            if (Array.isArray(object.material)) {
                object.material.forEach(mat => {
                    if (mat.isMeshStandardMaterial || mat.isMeshPhysicalMaterial) {
                        mat.envMap = scene.environment;
                        mat.needsUpdate = true;
                    }
                });
            } else {
                if (object.material.isMeshStandardMaterial || object.material.isMeshPhysicalMaterial) {
                    object.material.envMap = scene.environment;
                    object.material.needsUpdate = true;
                }
            }
        }
    });
}

// Fallback environment if HDRI fails to load
function createFallbackEnvironment() {
    // Create a simple scene with a large sphere for environment
    const envScene = new THREE.Scene();
    
    // Add a large sphere with gradient material
    const sphereGeometry = new THREE.SphereGeometry(100, 32, 16);
    const sphereMaterial = new THREE.MeshBasicMaterial({
        side: THREE.BackSide,
        color: 0xffffff
    });
    
    // Create gradient texture
    const gradientTexture = new THREE.CanvasTexture(createGradientCanvas());
    sphereMaterial.map = gradientTexture;
    
    const sphere = new THREE.Mesh(sphereGeometry, sphereMaterial);
    envScene.add(sphere);
    
    // Generate environment map from scene
    const envMap = pmremGenerator.fromScene(envScene, 0.04).texture;
    scene.environment = envMap;
    scene.background = gradientTexture;
    gradientTexture.mapping = THREE.EquirectangularReflectionMapping;
    
    updateMaterialsForEnvironment();
}

// Create a simple gradient canvas for fallback
function createGradientCanvas() {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 256;
    const ctx = canvas.getContext('2d');
    
    const gradient = ctx.createLinearGradient(0, 0, 0, canvas.height);
    gradient.addColorStop(0, '#87CEEB'); // Sky blue
    gradient.addColorStop(1, '#E0E0E0'); // Light gray
    
    ctx.fillStyle = gradient;
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    return canvas;
}

// Load default HDRI on startup
// Using a free HDRI from Poly Haven (you can replace with your own)
// For local file, use: loadHDRI('/path/to/your/hdri.hdr')
loadHDRI(defaultHDRIUrl);

// Grid helper
const gridHelper = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
scene.add(gridHelper);

// Loader
const loader = new GLTFLoader();
let currentModel = null;
let geometryNodeParams = {};
let menuGeometries = {}; // Store different geometries for Menu parameter

// Function to extract geometry node parameters from GLB
function extractGeometryNodeParams(gltf) {
    const params = {};
    
    // Method 1: Check userData on the scene or nodes
    if (gltf.scene.userData) {
        Object.assign(params, gltf.scene.userData);
    }
    
    // Method 2: Traverse all objects and check userData
    gltf.scene.traverse((object) => {
        if (object.userData && Object.keys(object.userData).length > 0) {
            // Preserve type information if available
            for (const [key, value] of Object.entries(object.userData)) {
                if (params[key] === undefined) {
                    // Check if it's a structured parameter
                    if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
                        params[key] = value;
                    } else {
                        // Infer type from value
                        if (typeof value === 'boolean') {
                            params[key] = { type: 'boolean', value: value };
                        } else if (typeof value === 'number') {
                            // Check if it's an integer
                            if (Number.isInteger(value)) {
                                params[key] = { type: 'integer', value: value, min: 0, max: 100 };
                            } else {
                                params[key] = { type: 'float', value: value, min: 0, max: 10 };
                            }
                        } else {
                            params[key] = value;
                        }
                    }
                }
            }
        }
        
        // Method 3: Check for custom attributes that might represent geometry node parameters
        if (object.geometry) {
            const attributes = object.geometry.attributes;
            for (let name in attributes) {
                if (name.startsWith('custom_') || name.startsWith('gn_')) {
                    // This could be a geometry node attribute
                    const attr = attributes[name];
                    if (attr.itemSize === 1) {
                        params[name] = {
                            type: 'attribute',
                            value: attr.array[0],
                            min: 0,
                            max: 10
                        };
                    }
                }
            }
        }
    });
    
    // Method 4: Check extras in the glTF structure
    if (gltf.parser && gltf.parser.json) {
        const extras = gltf.parser.json.extras;
        if (extras && extras.geometryNodeParams) {
            Object.assign(params, extras.geometryNodeParams);
        }
    }
    
    // Add default parameters if none found (for testing/demo)
    // These match your Blender geometry nodes setup
    if (Object.keys(params).length === 0) {
        console.warn('No parameters found in GLB. Using default parameters for demo.');
        params.Width = { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 };
        params.Height = { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 };
        params.Depth = { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 };
        params.X = { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 };
        params.Y = { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 };
        params.Z = { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 };
        params.Integer = { type: 'integer', value: 0, min: 0, max: 100 };
        params.Boolean = { type: 'boolean', value: false };
        params.Menu = { type: 'menu', value: 'Box', options: ['Box', 'Grid', 'Cone'] };
    }
    
    return params;
}

// Function to create UI controls for parameters
function createParameterControls(params) {
    const container = document.getElementById('parameter-controls');
    container.innerHTML = '';
    
    if (Object.keys(params).length === 0) {
        container.innerHTML = '<p style="color: #888; font-size: 12px; font-style: italic;">No geometry node parameters found. Make sure your Blender export includes custom properties.</p>';
        return;
    }
    
    // Group parameters logically
    const dimensionParams = ['Width', 'Height', 'Depth'];
    const positionParams = ['X', 'Y', 'Z'];
    
    for (const [key, value] of Object.entries(params)) {
        const controlItem = document.createElement('div');
        controlItem.className = 'control-item';
        
        const label = document.createElement('label');
        label.textContent = key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
        
        let input;
        let valueDisplay;
        
        // Handle structured parameters with type information
        if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
            const paramType = value.type || 'float';
            const currentValue = value.value !== undefined ? value.value : 
                                (paramType === 'boolean' ? false : 
                                 paramType === 'menu' ? (value.options ? value.options[0] : '') : 0);
            
            if (paramType === 'boolean') {
                // Boolean checkbox
                const checkboxContainer = document.createElement('div');
                checkboxContainer.style.display = 'flex';
                checkboxContainer.style.alignItems = 'center';
                checkboxContainer.style.gap = '10px';
                
                input = document.createElement('input');
                input.type = 'checkbox';
                input.checked = currentValue;
                input.id = `param-${key}`;
                
                valueDisplay = document.createElement('span');
                valueDisplay.className = 'value-display';
                valueDisplay.textContent = currentValue ? 'True' : 'False';
                
                input.addEventListener('change', (e) => {
                    const boolValue = e.target.checked;
                    valueDisplay.textContent = boolValue ? 'True' : 'False';
                    updateGeometryNodeParam(key, boolValue);
                });
                
                checkboxContainer.appendChild(input);
                checkboxContainer.appendChild(valueDisplay);
                controlItem.appendChild(label);
                controlItem.appendChild(checkboxContainer);
                
            } else if (paramType === 'menu' && value.options) {
                // Menu/Enum dropdown
                input = document.createElement('select');
                input.id = `param-${key}`;
                input.style.width = '100%';
                input.style.padding = '8px';
                input.style.background = 'rgba(255, 255, 255, 0.1)';
                input.style.border = '1px solid rgba(255, 255, 255, 0.2)';
                input.style.borderRadius = '4px';
                input.style.color = '#fff';
                input.style.fontSize = '14px';
                input.style.cursor = 'pointer';
                
                value.options.forEach((option, index) => {
                    const optionElement = document.createElement('option');
                    optionElement.value = option;
                    optionElement.textContent = option;
                    if (option === currentValue || (index === 0 && !currentValue)) {
                        optionElement.selected = true;
                    }
                    input.appendChild(optionElement);
                });
                
                valueDisplay = document.createElement('div');
                valueDisplay.className = 'value-display';
                valueDisplay.innerHTML = `Selected: <span id="param-${key}-value">${input.value}</span>`;
                
                input.addEventListener('change', (e) => {
                    valueDisplay.querySelector('span').textContent = e.target.value;
                    updateGeometryNodeParam(key, e.target.value);
                });
                
                controlItem.appendChild(label);
                controlItem.appendChild(input);
                controlItem.appendChild(valueDisplay);
                
            } else if (paramType === 'integer') {
                // Integer input
                const min = value.min !== undefined ? value.min : 0;
                const max = value.max !== undefined ? value.max : 100;
                
                input = document.createElement('input');
                input.type = 'range';
                input.min = min;
                input.max = max;
                input.step = value.step !== undefined ? value.step : 1;
                input.value = currentValue;
                input.id = `param-${key}`;
                
                const numberInput = document.createElement('input');
                numberInput.type = 'number';
                numberInput.min = min;
                numberInput.max = max;
                numberInput.step = value.step !== undefined ? value.step : 1;
                numberInput.value = currentValue;
                numberInput.id = `param-${key}-number`;
                
                valueDisplay = document.createElement('div');
                valueDisplay.className = 'value-display';
                valueDisplay.innerHTML = `Value: <span id="param-${key}-value">${currentValue}</span>`;
                
                // Sync range and number inputs
                input.addEventListener('input', (e) => {
                    const val = parseInt(e.target.value);
                    numberInput.value = val;
                    valueDisplay.querySelector('span').textContent = val;
                    updateGeometryNodeParam(key, val);
                });
                
                numberInput.addEventListener('input', (e) => {
                    const val = Math.max(min, Math.min(max, parseInt(e.target.value) || 0));
                    input.value = val;
                    numberInput.value = val;
                    valueDisplay.querySelector('span').textContent = val;
                    updateGeometryNodeParam(key, val);
                });
                
                controlItem.appendChild(label);
                controlItem.appendChild(input);
                controlItem.appendChild(numberInput);
                controlItem.appendChild(valueDisplay);
                
            } else {
                // Float parameter
                const min = value.min !== undefined ? value.min : 0;
                const max = value.max !== undefined ? value.max : 10;
                
                input = document.createElement('input');
                input.type = 'range';
                input.min = min;
                input.max = max;
                input.step = value.step !== undefined ? value.step : 0.01;
                input.value = currentValue;
                input.id = `param-${key}`;
                
                const numberInput = document.createElement('input');
                numberInput.type = 'number';
                numberInput.min = min;
                numberInput.max = max;
                numberInput.step = value.step !== undefined ? value.step : 0.01;
                numberInput.value = currentValue;
                numberInput.id = `param-${key}-number`;
                
                valueDisplay = document.createElement('div');
                valueDisplay.className = 'value-display';
                valueDisplay.innerHTML = `Value: <span id="param-${key}-value">${currentValue.toFixed(2)}</span>`;
                
                // Sync range and number inputs
                input.addEventListener('input', (e) => {
                    const val = parseFloat(e.target.value);
                    numberInput.value = val;
                    valueDisplay.querySelector('span').textContent = val.toFixed(2);
                    updateGeometryNodeParam(key, val);
                });
                
                numberInput.addEventListener('input', (e) => {
                    const val = Math.max(min, Math.min(max, parseFloat(e.target.value) || 0));
                    input.value = val;
                    numberInput.value = val;
                    valueDisplay.querySelector('span').textContent = val.toFixed(2);
                    updateGeometryNodeParam(key, val);
                });
                
                controlItem.appendChild(label);
                controlItem.appendChild(input);
                controlItem.appendChild(numberInput);
                controlItem.appendChild(valueDisplay);
            }
        } else if (typeof value === 'number') {
            // Simple numeric parameter (fallback)
            input = document.createElement('input');
            input.type = 'range';
            input.min = 0;
            input.max = 10;
            input.step = 0.01;
            input.value = value;
            input.id = `param-${key}`;
            
            valueDisplay = document.createElement('div');
            valueDisplay.className = 'value-display';
            valueDisplay.innerHTML = `Value: <span id="param-${key}-value">${value.toFixed(2)}</span>`;
            
            input.addEventListener('input', (e) => {
                valueDisplay.querySelector('span').textContent = parseFloat(e.target.value).toFixed(2);
                updateGeometryNodeParam(key, parseFloat(e.target.value));
            });
            
            controlItem.appendChild(label);
            controlItem.appendChild(input);
            controlItem.appendChild(valueDisplay);
        } else {
            // Display only (non-numeric)
            const display = document.createElement('p');
            display.style.color = '#888';
            display.style.fontSize = '12px';
            display.textContent = `${key}: ${value}`;
            controlItem.appendChild(label);
            controlItem.appendChild(display);
        }
        
        container.appendChild(controlItem);
    }
}

// Debounce timer for parameter updates
let updateTimer = null;
const UPDATE_DEBOUNCE_MS = 300; // Wait 300ms after last change before regenerating

// Function to update geometry node parameters at runtime
async function updateGeometryNodeParam(paramName, value) {
    if (!currentModel) return;
    
    // Update stored parameter
    if (geometryNodeParams[paramName]) {
        if (typeof geometryNodeParams[paramName] === 'object') {
            geometryNodeParams[paramName].value = value;
        } else {
            geometryNodeParams[paramName] = value;
        }
    } else {
        geometryNodeParams[paramName] = value;
    }
    
    console.log(`Updating parameter: ${paramName} = ${value}`);
    
    // Update userData
    currentModel.traverse((object) => {
        if (object.userData) {
            object.userData[paramName] = value;
        }
    });
    
    // Prepare parameters for real-time update (same format as regenerateGeometry)
    const params = {};
    for (const [key, value] of Object.entries(geometryNodeParams)) {
        if (typeof value === 'object' && value !== null && 'value' in value) {
            params[key] = value.value;
        } else {
            params[key] = value;
        }
    }
    
    // ALWAYS try to send real-time update to Blender addon (independent of Python server)
    // This works even if blender-server.py is not running
    blenderGeometryService.updateRealtime(params).catch(() => {
        // Silently fail - real-time updates are optional
    });
    
    // Try to use Blender geometry nodes for GLB generation if Python server is available
    if (blenderGeometryService.isAvailable) {
        // Debounce: wait a bit before regenerating to avoid too many requests
        clearTimeout(updateTimer);
        updateTimer = setTimeout(async () => {
            await regenerateGeometryWithBlender();
        }, UPDATE_DEBOUNCE_MS);
    } else {
        // Fallback: Use simple transformations
        applyFallbackTransformations(paramName, value);
    }
}

// Regenerate geometry using Blender geometry nodes
async function regenerateGeometryWithBlender() {
    try {
        // Show loading indicator
        const loadingIndicator = document.getElementById('regenerating-indicator');
        if (loadingIndicator) loadingIndicator.style.display = 'block';
        
        // Prepare parameters for Blender
        const params = {};
        for (const [key, value] of Object.entries(geometryNodeParams)) {
            if (typeof value === 'object' && value !== null && 'value' in value) {
                params[key] = value.value;
            } else {
                params[key] = value;
            }
        }
        
        console.log('🔄 Regenerating geometry with Blender using params:', params);
        
        // Call Blender server to regenerate geometry
        console.log('📡 Requesting geometry regeneration from Blender server...');
        const filename = await blenderGeometryService.regenerateGeometry(params);
        console.log(`📦 GLB file generated: ${filename}`);
        
        // Load the regenerated geometry from generated folder
        console.log('🔄 Loading regenerated geometry into Three.js...');
        const newModel = await blenderGeometryService.loadRegeneratedGeometry(filename, loader);
        console.log('✅ Geometry loaded successfully');
        
        // Preserve position and rotation if model already exists
        let oldPosition = null;
        let oldRotation = null;
        let oldScale = null;
        let wasPositioned = false;
        
        if (currentModel) {
            oldPosition = currentModel.position.clone();
            oldRotation = currentModel.rotation.clone();
            oldScale = currentModel.scale.clone();
            wasPositioned = true;
            
            // Remove old model
            scene.remove(currentModel);
            currentModel.traverse((object) => {
                if (object.geometry) object.geometry.dispose();
                if (object.material) {
                    if (Array.isArray(object.material)) {
                        object.material.forEach(mat => mat.dispose());
                    } else {
                        object.material.dispose();
                    }
                }
            });
        }
        
        // Add new model
        currentModel = newModel;
        
        // Preserve the view - don't re-center if model already existed
        if (wasPositioned && oldPosition && oldRotation) {
            // Model was already positioned, preserve it
            currentModel.position.copy(oldPosition);
            currentModel.rotation.copy(oldRotation);
            // Don't copy old scale - use the new geometry's natural scale
        } else {
            // First load - center and scale
            const box = new THREE.Box3().setFromObject(currentModel);
            const center = box.getCenter(new THREE.Vector3());
            const size = box.getSize(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);
            if (maxDim > 0) {
                const scale = 5 / maxDim;
                currentModel.scale.multiplyScalar(scale);
                currentModel.position.sub(center.multiplyScalar(scale));
            }
        }
        
        scene.add(currentModel);
        
        console.log('📦 New geometry added to scene');
        console.log('   Position:', currentModel.position);
        console.log('   Scale:', currentModel.scale);
        
        // Enable shadows
        currentModel.traverse((object) => {
            if (object.isMesh) {
                object.castShadow = true;
                object.receiveShadow = true;
                if (scene.environment && object.material) {
                    if (Array.isArray(object.material)) {
                        object.material.forEach(mat => {
                            if (mat.isMeshStandardMaterial || mat.isMeshPhysicalMaterial) {
                                mat.envMap = scene.environment;
                                mat.needsUpdate = true;
                            }
                        });
                    } else {
                        if (object.material.isMeshStandardMaterial || object.material.isMeshPhysicalMaterial) {
                            object.material.envMap = scene.environment;
                            object.material.needsUpdate = true;
                        }
                    }
                }
            }
        });
        
        // Update camera
        controls.target.copy(currentModel.position);
        controls.update();
        
        console.log('✅ Geometry regenerated successfully using Blender geometry nodes!');
        
        // Hide loading indicator
        if (loadingIndicator) loadingIndicator.style.display = 'none';
        
    } catch (error) {
        console.error('❌ Failed to regenerate geometry with Blender:', error);
        console.error('Error details:', error.message);
        console.error('Error stack:', error.stack);
        console.log('⚠️ Falling back to simple transformations');
        
        // Fallback to simple transformations
        const paramName = Object.keys(geometryNodeParams).find(key => 
            geometryNodeParams[key]?.value !== undefined || geometryNodeParams[key] !== undefined
        );
        if (paramName) {
            const value = geometryNodeParams[paramName]?.value || geometryNodeParams[paramName];
            applyFallbackTransformations(paramName, value);
        }
        
        const loadingIndicator = document.getElementById('regenerating-indicator');
        if (loadingIndicator) loadingIndicator.style.display = 'none';
        
        // Show error to user
        alert(`Failed to regenerate geometry: ${error.message}\n\nCheck browser console for details.`);
    }
}

// Fallback transformations when Blender server is not available
function applyFallbackTransformations(paramName, value) {
    // Handle specific parameter types with simple transforms
    if (paramName === 'Width' || paramName === 'Height' || paramName === 'Depth') {
        const width = geometryNodeParams.Width?.value || geometryNodeParams.Width || 2;
        const height = geometryNodeParams.Height?.value || geometryNodeParams.Height || 2;
        const depth = geometryNodeParams.Depth?.value || geometryNodeParams.Depth || 2;
        
        currentModel.traverse((object) => {
            if (object.geometry) {
                if (paramName === 'Width') object.scale.x = width / 2;
                if (paramName === 'Height') object.scale.y = height / 2;
                if (paramName === 'Depth') object.scale.z = depth / 2;
            }
        });
    }
    
    if (paramName === 'X' || paramName === 'Y' || paramName === 'Z') {
        const x = geometryNodeParams.X?.value || geometryNodeParams.X || 0;
        const y = geometryNodeParams.Y?.value || geometryNodeParams.Y || 0;
        const z = geometryNodeParams.Z?.value || geometryNodeParams.Z || 0;
        
        currentModel.position.set(x, y, z);
    }
}

// Load GLB file
function loadGLB(file) {
    if (currentModel) {
        scene.remove(currentModel);
        // Dispose of geometries and materials
        currentModel.traverse((object) => {
            if (object.geometry) object.geometry.dispose();
            if (object.material) {
                if (Array.isArray(object.material)) {
                    object.material.forEach(mat => mat.dispose());
                } else {
                    object.material.dispose();
                }
            }
        });
    }
    
    loader.load(
        URL.createObjectURL(file),
        (gltf) => {
            currentModel = gltf.scene;
            
            // Center and scale the model
            const box = new THREE.Box3().setFromObject(currentModel);
            const center = box.getCenter(new THREE.Vector3());
            const size = box.getSize(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);
            const scale = 5 / maxDim;
            
            currentModel.scale.multiplyScalar(scale);
            currentModel.position.sub(center.multiplyScalar(scale));
            
            scene.add(currentModel);
            
            // Enable shadows on loaded model
            currentModel.traverse((object) => {
                if (object.isMesh) {
                    object.castShadow = true;
                    object.receiveShadow = true;
                    
                    // Update materials to use environment map if available
                    if (scene.environment) {
                        if (Array.isArray(object.material)) {
                            object.material.forEach(mat => {
                                if (mat.isMeshStandardMaterial || mat.isMeshPhysicalMaterial) {
                                    mat.envMap = scene.environment;
                                    mat.needsUpdate = true;
                                }
                            });
                        } else {
                            if (object.material.isMeshStandardMaterial || object.material.isMeshPhysicalMaterial) {
                                object.material.envMap = scene.environment;
                                object.material.needsUpdate = true;
                            }
                        }
                    }
                }
            });
            
            // Extract and create controls for geometry node parameters
            const params = extractGeometryNodeParams(gltf);
            geometryNodeParams = params;
            
            console.log('✅ Model loaded:', gltf);
            console.log('📋 Extracted Parameters:', params);
            console.log('🔑 Parameter keys:', Object.keys(params));
            console.log('📊 Parameter count:', Object.keys(params).length);
            
            // Debug: Check userData on all objects
            console.log('=== Debugging Parameter Extraction ===');
            let foundUserData = false;
            gltf.scene.traverse((object) => {
                if (object.userData && Object.keys(object.userData).length > 0) {
                    foundUserData = true;
                    console.log(`✅ Object "${object.name}" has userData:`, object.userData);
                }
            });
            
            if (!foundUserData) {
                console.warn('⚠️ No userData found on any objects in the GLB file.');
                console.warn('💡 Make sure your Blender export includes custom properties.');
                console.warn('📖 See BLENDER_SETUP_INSTRUCTIONS.md for how to export with custom properties.');
            }
            
            // Check glTF extras
            if (gltf.parser && gltf.parser.json) {
                console.log('📦 glTF JSON extras:', gltf.parser.json.extras);
                if (gltf.parser.json.extras) {
                    console.log('✅ Found extras in glTF JSON');
                } else {
                    console.warn('⚠️ No extras found in glTF JSON');
                }
            }
            
            // Always create controls, even if params are empty (will show default message)
            createParameterControls(params);
            
            if (Object.keys(params).length === 0) {
                console.error('❌ No parameters extracted from GLB file!');
                console.error('💡 The GLB file may not have custom properties exported.');
                console.error('📖 Please check BLENDER_SETUP_INSTRUCTIONS.md for export instructions.');
            } else {
                console.log('✅ Parameters extracted successfully!');
            }
            
            // Update camera to look at the model
            controls.target.copy(currentModel.position);
            controls.update();
        },
        (progress) => {
            console.log('Loading progress:', (progress.loaded / progress.total * 100) + '%');
        },
        (error) => {
            console.error('Error loading model:', error);
            alert('Error loading model. Please check the console for details.');
        }
    );
}

// Blender Viewport Stream
let viewportStreamActive = false;
let viewportImage = null;

function startViewportStream() {
    if (viewportStreamActive) return;
    
    const viewportImg = document.getElementById('blender-viewport');
    const viewportStatus = document.getElementById('viewport-status');
    const viewportContainer = document.getElementById('blender-viewport-container');
    
    if (!viewportImg || !viewportStatus) return;
    
    viewportStreamActive = true;
    viewportContainer.style.display = 'block';
    viewportStatus.textContent = 'Connecting to Blender viewport...';
    
    // Start MJPEG stream
    const streamUrl = 'http://localhost:8766/viewport';
    viewportImg.src = streamUrl;
    
    viewportImg.onload = () => {
        viewportStatus.textContent = 'Streaming...';
        viewportStatus.style.color = '#4CAF50';
    };
    
    viewportImg.onerror = () => {
        viewportStatus.textContent = 'Stream unavailable (Blender addon may not be running)';
        viewportStatus.style.color = '#f44336';
        viewportStreamActive = false;
    };
}

function stopViewportStream() {
    const viewportImg = document.getElementById('blender-viewport');
    const viewportContainer = document.getElementById('blender-viewport-container');
    
    if (viewportImg) {
        viewportImg.src = '';
    }
    if (viewportContainer) {
        viewportContainer.style.display = 'none';
    }
    viewportStreamActive = false;
}

// Toggle viewport stream
document.addEventListener('DOMContentLoaded', () => {
    const toggleBtn = document.getElementById('toggle-viewport');
    const showBtn = document.getElementById('show-blender-viewport');
    
    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            const container = document.getElementById('blender-viewport-container');
            if (container.style.display === 'none') {
                startViewportStream();
                toggleBtn.textContent = 'Hide';
            } else {
                stopViewportStream();
                toggleBtn.textContent = 'Show';
            }
        });
    }
    
    if (showBtn) {
        showBtn.addEventListener('click', () => {
            startViewportStream();
            const toggleBtn = document.getElementById('toggle-viewport');
            if (toggleBtn) toggleBtn.textContent = 'Hide';
        });
    }
    
    // Auto-start viewport stream if Blender real-time server is available
    setTimeout(async () => {
        await blenderGeometryService.checkRealtimeServer();
        if (blenderGeometryService.isRealtimeAvailable) {
            // Don't auto-start, let user click button
            console.log('✅ Blender viewport streaming available - click "Show Blender Viewport" to start');
        }
    }, 2000);
});

// Initialize parameters from Blender file on page load
window.addEventListener('DOMContentLoaded', async () => {
    // Wait for server to be available
    await blenderGeometryService.checkServer();
    
    if (blenderGeometryService.isAvailable) {
        try {
            console.log('📡 Fetching parameters from Blender file...');
            const params = await blenderGeometryService.getParameters();
            
            if (Object.keys(params).length > 0) {
                geometryNodeParams = params;
                createParameterControls(params);
                console.log('✅ Parameters loaded from Blender file:', Object.keys(params));
                
                // Generate initial geometry with default values
                console.log('🔄 Generating initial geometry with default parameters...');
                await regenerateGeometryWithBlender();
            } else {
                console.warn('⚠️ No parameters found in Blender file. Using defaults.');
                // Use default parameters as fallback
                const defaultParams = {
                    Width: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                    Height: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                    Depth: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                    X: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                    Y: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                    Z: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                    Integer: { type: 'integer', value: 0, min: 0, max: 100 },
                    Boolean: { type: 'boolean', value: false },
                    Menu: { type: 'menu', value: 'Box', options: ['Box', 'Grid', 'Cone'] }
                };
                geometryNodeParams = defaultParams;
                createParameterControls(defaultParams);
                await regenerateGeometryWithBlender();
            }
        } catch (error) {
            console.error('❌ Failed to load parameters from Blender:', error);
            console.log('💡 Using default parameters instead.');
            // Use default parameters as fallback
            const defaultParams = {
                Width: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                Height: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                Depth: { type: 'float', value: 2.0, min: 0.1, max: 10, step: 0.1 },
                X: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                Y: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                Z: { type: 'float', value: 0.0, min: -10, max: 10, step: 0.1 },
                Integer: { type: 'integer', value: 0, min: 0, max: 100 },
                Boolean: { type: 'boolean', value: false },
                Menu: { type: 'menu', value: 'Box', options: ['Box', 'Grid', 'Cone'] }
            };
            geometryNodeParams = defaultParams;
            createParameterControls(defaultParams);
        }
    } else {
        console.warn('⚠️ Blender server not available. Parameters will not be loaded.');
    }
});

// File input handler
document.getElementById('file-input').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        loadGLB(file);
    }
});

// Rotation speed control
const rotationSpeedControl = document.getElementById('rotation-speed');
const rotationSpeedValue = document.getElementById('rotation-speed-value');
let rotationSpeed = 0.5;

rotationSpeedControl.addEventListener('input', (e) => {
    rotationSpeed = parseFloat(e.target.value);
    rotationSpeedValue.textContent = rotationSpeed;
});

// Lighting controls
function setupLightingControls() {
    // Ambient light
    const ambientControl = document.getElementById('ambient-intensity');
    const ambientValue = document.getElementById('ambient-intensity-value');
    if (ambientControl) {
        ambientControl.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            lights.ambient.intensity = val;
            ambientValue.textContent = val.toFixed(1);
        });
    }

    // Directional light
    const directionalControl = document.getElementById('directional-intensity');
    const directionalValue = document.getElementById('directional-intensity-value');
    if (directionalControl) {
        directionalControl.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            lights.directional.intensity = val;
            directionalValue.textContent = val.toFixed(1);
        });
    }

    // Point light
    const pointControl = document.getElementById('point-intensity');
    const pointValue = document.getElementById('point-intensity-value');
    if (pointControl) {
        pointControl.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            lights.point.intensity = val;
            pointValue.textContent = val.toFixed(1);
        });
    }

    // Spot light
    const spotControl = document.getElementById('spot-intensity');
    const spotValue = document.getElementById('spot-intensity-value');
    if (spotControl) {
        spotControl.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            lights.spot.intensity = val;
            spotValue.textContent = val.toFixed(1);
        });
    }

    // Hemisphere light
    const hemisphereControl = document.getElementById('hemisphere-intensity');
    const hemisphereValue = document.getElementById('hemisphere-intensity-value');
    if (hemisphereControl) {
        hemisphereControl.addEventListener('input', (e) => {
            const val = parseFloat(e.target.value);
            lights.hemisphere.intensity = val;
            hemisphereValue.textContent = val.toFixed(1);
        });
    }

    // Light helpers toggle
    const showHelpersCheckbox = document.getElementById('show-light-helpers');
    if (showHelpersCheckbox) {
        showHelpersCheckbox.addEventListener('change', (e) => {
            Object.values(lightHelpers).forEach(helper => {
                helper.visible = e.target.checked;
            });
        });
    }

    // Shadows toggle
    const shadowsCheckbox = document.getElementById('enable-shadows');
    if (shadowsCheckbox) {
        shadowsCheckbox.addEventListener('change', (e) => {
            renderer.shadowMap.enabled = e.target.checked;
            lights.directional.castShadow = e.target.checked;
            lights.point.castShadow = e.target.checked;
            lights.spot.castShadow = e.target.checked;
            
            // Enable shadows on loaded models
            if (currentModel) {
                currentModel.traverse((object) => {
                    if (object.isMesh) {
                        object.castShadow = e.target.checked;
                        object.receiveShadow = e.target.checked;
                    }
                });
            }
        });
    }
}

// Initialize lighting controls
setupLightingControls();

// Animation loop
function animate() {
    requestAnimationFrame(animate);
    
    // Rotate model if it exists
    if (currentModel && rotationSpeed > 0) {
        currentModel.rotation.y += 0.01 * rotationSpeed;
    }
    
    // Update light helpers if visible
    if (lightHelpers.directional.visible) {
        lightHelpers.directional.update();
    }
    if (lightHelpers.point.visible) {
        lightHelpers.point.update();
    }
    if (lightHelpers.spot.visible) {
        lightHelpers.spot.update();
    }
    if (lightHelpers.hemisphere.visible) {
        lightHelpers.hemisphere.update();
    }
    
    controls.update();
    renderer.render(scene, camera);
}

// Handle window resize
window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
});

// Update Blender server status
function updateBlenderStatus() {
    const statusElement = document.getElementById('blender-status-text');
    const statusContainer = document.getElementById('blender-status');
    
    if (statusElement) {
        if (blenderGeometryService.isAvailable) {
            statusElement.textContent = '✅ Blender Geometry Nodes: Active';
            statusElement.style.color = '#4CAF50';
            if (statusContainer) {
                statusContainer.style.background = 'rgba(76, 175, 80, 0.1)';
            }
        } else {
            statusElement.textContent = '⚠️ Blender server not available (using fallback)';
            statusElement.style.color = '#ff9800';
            if (statusContainer) {
                statusContainer.style.background = 'rgba(255, 152, 0, 0.1)';
            }
        }
    }
}

// Set up status change callback
blenderGeometryService.onStatusChange = (isAvailable) => {
    updateBlenderStatus();
};

// Check Blender server status periodically
setInterval(async () => {
    await blenderGeometryService.checkServer();
}, 5000);

// Initial check and status update
blenderGeometryService.checkServer().then(() => {
    updateBlenderStatus();
});

// Start animation
animate();

// Export function for external use
window.updateGeometryNodeParam = updateGeometryNodeParam;
window.geometryNodeParams = geometryNodeParams;
window.blenderGeometryService = blenderGeometryService;

