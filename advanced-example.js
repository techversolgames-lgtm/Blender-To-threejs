// Advanced example: Real-time geometry modification using shaders
// This demonstrates how to modify mesh geometry at runtime similar to Blender geometry nodes

import * as THREE from 'three';

/**
 * Creates a custom shader material that can modify geometry based on parameters
 * This mimics some geometry node operations like displacement, scaling, etc.
 */
export function createParameterizedMaterial(params = {}) {
    const uniforms = {
        u_time: { value: 0 },
        u_displacement: { value: params.displacement || 0 },
        u_scale: { value: params.scale || 1.0 },
        u_waveAmplitude: { value: params.waveAmplitude || 0 },
        u_waveFrequency: { value: params.waveFrequency || 1.0 },
        u_color: { value: new THREE.Color(params.color || 0x4CAF50) }
    };

    const vertexShader = `
        uniform float u_time;
        uniform float u_displacement;
        uniform float u_scale;
        uniform float u_waveAmplitude;
        uniform float u_waveFrequency;
        
        varying vec3 vPosition;
        varying vec3 vNormal;
        
        void main() {
            vPosition = position;
            vNormal = normal;
            
            vec3 pos = position;
            
            // Example: Wave displacement (similar to geometry nodes)
            if (u_waveAmplitude > 0.0) {
                float wave = sin(pos.x * u_waveFrequency + u_time) * u_waveAmplitude;
                pos.y += wave;
            }
            
            // Scale transformation
            pos *= u_scale;
            
            // General displacement along normal
            pos += normal * u_displacement;
            
            vec4 mvPosition = modelViewMatrix * vec4(pos, 1.0);
            gl_Position = projectionMatrix * mvPosition;
        }
    `;

    const fragmentShader = `
        uniform vec3 u_color;
        varying vec3 vPosition;
        varying vec3 vNormal;
        
        void main() {
            vec3 normal = normalize(vNormal);
            vec3 lightDir = normalize(vec3(1.0, 1.0, 1.0));
            float diff = max(dot(normal, lightDir), 0.3);
            
            vec3 color = u_color * diff;
            gl_FragColor = vec4(color, 1.0);
        }
    `;

    return new THREE.ShaderMaterial({
        uniforms,
        vertexShader,
        fragmentShader,
        side: THREE.DoubleSide
    });
}

/**
 * Modifies geometry attributes directly (for more complex operations)
 */
export function modifyGeometryAttributes(geometry, params) {
    const positions = geometry.attributes.position;
    const normals = geometry.attributes.normal;
    
    if (!positions || !normals) return;
    
    // Example: Modify positions based on parameters
    for (let i = 0; i < positions.count; i++) {
        const x = positions.getX(i);
        const y = positions.getY(i);
        const z = positions.getZ(i);
        
        // Example transformations
        if (params.twist) {
            const angle = x * params.twist;
            const newX = x * Math.cos(angle) - z * Math.sin(angle);
            const newZ = x * Math.sin(angle) + z * Math.cos(angle);
            positions.setX(i, newX);
            positions.setZ(i, newZ);
        }
        
        if (params.bend) {
            const bendAmount = y * params.bend;
            positions.setX(i, x + bendAmount);
        }
        
        if (params.noise) {
            // Simple noise displacement
            const noise = Math.sin(x * 10 + y * 10) * params.noise;
            positions.setY(i, y + noise);
        }
    }
    
    positions.needsUpdate = true;
    geometry.computeVertexNormals();
}

/**
 * Creates a parameterized mesh that can be modified at runtime
 */
export function createParameterizedMesh(geometry, initialParams = {}) {
    const material = createParameterizedMaterial(initialParams);
    const mesh = new THREE.Mesh(geometry, material);
    
    // Store parameters
    mesh.userData.geometryParams = { ...initialParams };
    
    // Method to update parameters
    mesh.updateParams = function(newParams) {
        Object.assign(this.userData.geometryParams, newParams);
        
        // Update shader uniforms
        if (this.material.uniforms) {
            Object.keys(newParams).forEach(key => {
                if (this.material.uniforms[`u_${key}`]) {
                    this.material.uniforms[`u_${key}`].value = newParams[key];
                }
            });
        }
        
        // For complex modifications, regenerate geometry
        if (newParams.twist || newParams.bend || newParams.noise) {
            // Clone original geometry to avoid cumulative modifications
            if (!this.userData.originalGeometry) {
                this.userData.originalGeometry = geometry.clone();
            }
            const newGeometry = this.userData.originalGeometry.clone();
            modifyGeometryAttributes(newGeometry, this.userData.geometryParams);
            this.geometry.dispose();
            this.geometry = newGeometry;
        }
    };
    
    return mesh;
}

/**
 * Example usage in your main.js:
 * 
 * import { createParameterizedMesh } from './advanced-example.js';
 * 
 * loader.load('model.glb', (gltf) => {
 *     const mesh = gltf.scene.children[0];
 *     const paramMesh = createParameterizedMesh(mesh.geometry, {
 *         displacement: 0.5,
 *         scale: 1.0,
 *         waveAmplitude: 0.2,
 *         waveFrequency: 2.0
 *     });
 *     scene.add(paramMesh);
 *     
 *     // Update parameters
 *     paramMesh.updateParams({ displacement: 1.0, waveAmplitude: 0.5 });
 * });
 */





