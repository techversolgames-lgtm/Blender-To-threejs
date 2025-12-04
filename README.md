# Blender Geometry Nodes Configurator

A Three.js application that connects to Blender to enable real-time geometry node parameter updates and viewport streaming.

## Features

- 🎨 **Real-time Parameter Updates**: Change geometry node parameters in the web UI and see updates instantly in Blender
- 📺 **Live Viewport Streaming**: Stream Blender's 3D viewport directly to the web page
- 🔄 **Automatic GLB Generation**: Blender server regenerates geometry and saves GLB files automatically
- 🎛️ **Dynamic UI Controls**: Automatically generates sliders, checkboxes, and dropdowns based on Blender geometry node inputs
- ⚡ **Multi-threaded Server**: Handles streaming and parameter updates simultaneously

## Architecture

The project uses a two-server architecture:

1. **Python Server** (`blender-server.py`): Runs Blender in the background to regenerate GLB files
2. **Blender Addon** (`blender_realtime_addon.py`): Runs inside Blender to receive real-time parameter updates and stream the viewport

## Setup

### Prerequisites

- Node.js and npm
- Python 3.x
- Blender 4.5+ (for geometry nodes)

### Installation

1. **Install Node.js dependencies:**
```bash
npm install
```

2. **Install Blender Addon:**
   - Open Blender
   - Go to Edit > Preferences > Add-ons
   - Click "Install..." and select `blender_realtime_addon.py`
   - Enable the addon
   - In the 3D Viewport sidebar (N key), find "Real-time Update" panel
   - Click "Start Server"

3. **Start Python Server (optional, for GLB generation):**
```bash
python blender-server.py
```

4. **Start Development Server:**
```bash
npm run dev
```

5. **Open your browser** to `http://localhost:5173`

## Usage

### Setting Up Blender Geometry Nodes

1. Create geometry nodes on your object in Blender
2. Add custom properties to your object (Width, Height, Depth, etc.)
3. Connect custom properties to geometry node inputs
4. See `BLENDER_SETUP_INSTRUCTIONS.md` for detailed steps

### Using the Web Interface

1. **Load Parameters**: Parameters are automatically fetched from your Blender file on page load
2. **Change Values**: Adjust sliders/controls in the web UI
3. **Real-time Updates**: Changes appear instantly in Blender's viewport (if addon server is running)
4. **Viewport Streaming**: Click "Show Blender Viewport" to see Blender's viewport in the web page
5. **GLB Generation**: Modified geometry is automatically saved to `generated/` folder

## Project Structure

```
.
├── index.html                      # Main HTML file
├── main.js                        # Three.js scene and UI logic
├── blender-geometry-service.js    # Service to communicate with Blender servers
├── blender-server.py              # Python server for GLB generation
├── blender_realtime_addon.py      # Blender addon for real-time updates
├── blender_export_script.py       # Script to add custom properties in Blender
├── vite.config.js                 # Vite configuration
└── generated/                     # Auto-generated GLB files (gitignored)
```

## Server Ports

- **Python Server**: `http://localhost:8765` (GLB generation)
- **Blender Addon**: `http://localhost:8766` (Real-time updates & streaming)

## Features in Detail

### Real-time Parameter Updates

When you change a parameter in the web UI:
1. Request is sent to Blender addon server (port 8766)
2. Addon updates geometry node modifier inputs
3. Blender viewport automatically refreshes
4. Geometry updates in real-time

### Viewport Streaming

The Blender addon captures the 3D viewport at ~10 FPS and streams it as MJPEG to the web page. This allows you to see Blender's viewport directly in your browser.

### GLB Generation

When parameters change:
1. Request is sent to Python server (port 8765)
2. Blender regenerates geometry with new parameters
3. GLB file is saved to `generated/` folder
4. Three.js loads the new GLB file

## Troubleshooting

See `TROUBLESHOOTING.md` for common issues and solutions.

## Documentation

- `BLENDER_SETUP_INSTRUCTIONS.md` - How to set up geometry nodes in Blender
- `QUICK_START.md` - Quick start guide
- `TROUBLESHOOTING.md` - Common issues and fixes

## License

MIT
