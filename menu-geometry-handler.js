/**
 * Helper module for handling Menu parameter geometry swapping
 * This demonstrates how to swap between different geometries based on Menu selection
 */

import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

/**
 * Loads multiple GLB files for different menu options
 * @param {Object} fileMap - Map of menu values to file paths/URLs
 * @returns {Promise<Object>} Map of menu values to loaded scenes
 */
export async function loadMenuGeometries(fileMap) {
    const loader = new GLTFLoader();
    const geometries = {};
    
    const loadPromises = Object.entries(fileMap).map(async ([menuValue, file]) => {
        return new Promise((resolve, reject) => {
            if (file instanceof File) {
                loader.load(
                    URL.createObjectURL(file),
                    (gltf) => resolve({ menuValue, scene: gltf.scene }),
                    undefined,
                    (error) => reject(error)
                );
            } else {
                loader.load(
                    file,
                    (gltf) => resolve({ menuValue, scene: gltf.scene }),
                    undefined,
                    (error) => reject(error)
                );
            }
        });
    });
    
    try {
        const results = await Promise.all(loadPromises);
        results.forEach(({ menuValue, scene }) => {
            geometries[menuValue] = scene;
        });
        return geometries;
    } catch (error) {
        console.error('Error loading menu geometries:', error);
        throw error;
    }
}

/**
 * Swaps the current model based on menu selection
 * @param {THREE.Scene} scene - Three.js scene
 * @param {THREE.Object3D} currentModel - Current model to replace
 * @param {Object} menuGeometries - Map of menu values to geometries
 * @param {string} menuValue - Selected menu value
 * @returns {THREE.Object3D} New current model
 */
export function swapMenuGeometry(scene, currentModel, menuGeometries, menuValue) {
    if (!menuGeometries[menuValue]) {
        console.warn(`No geometry found for menu value: ${menuValue}`);
        return currentModel;
    }
    
    // Remove old model
    if (currentModel) {
        scene.remove(currentModel);
        // Dispose of old resources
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
    
    // Clone and add new geometry
    const newModel = menuGeometries[menuValue].clone();
    
    // Preserve position and scale from previous model
    if (currentModel) {
        newModel.position.copy(currentModel.position);
        newModel.rotation.copy(currentModel.rotation);
        newModel.scale.copy(currentModel.scale);
    }
    
    scene.add(newModel);
    return newModel;
}

/**
 * Example usage in main.js:
 * 
 * import { loadMenuGeometries, swapMenuGeometry } from './menu-geometry-handler.js';
 * 
 * // Load all menu options
 * const menuFiles = {
 *     'Box': 'path/to/box.glb',
 *     'Grid': 'path/to/grid.glb',
 *     'Cone': 'path/to/cone.glb'
 * };
 * 
 * const menuGeometries = await loadMenuGeometries(menuFiles);
 * 
 * // When Menu parameter changes:
 * function updateGeometryNodeParam(paramName, value) {
 *     if (paramName === 'Menu') {
 *         currentModel = swapMenuGeometry(scene, currentModel, menuGeometries, value);
 *     }
 *     // ... other parameter updates
 * }
 */





