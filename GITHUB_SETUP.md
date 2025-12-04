# GitHub Setup Instructions

## Option 1: Create Repository on GitHub Website

1. Go to https://github.com/new
2. Repository name: `blender-geometry-nodes-configurator` (or your preferred name)
3. Description: "Real-time Blender Geometry Nodes Configurator with Three.js"
4. Choose Public or Private
5. **DO NOT** initialize with README, .gitignore, or license (we already have these)
6. Click "Create repository"

## Option 2: Use GitHub CLI (if installed)

```bash
gh repo create blender-geometry-nodes-configurator --public --source=. --remote=origin --push
```

## After Creating Repository

Once you have the repository URL, run:

```bash
git remote add origin https://github.com/YOUR_USERNAME/blender-geometry-nodes-configurator.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

