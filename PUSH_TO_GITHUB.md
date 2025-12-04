# Push to GitHub - Quick Guide

## Step 1: Create GitHub Repository

1. Go to: https://github.com/new
2. Repository name: `blender-geometry-nodes-configurator`
3. Description: "Real-time Blender Geometry Nodes Configurator with Three.js"
4. Choose **Public** or **Private**
5. **DO NOT** check "Initialize with README" (we already have one)
6. Click **"Create repository"**

## Step 2: Copy the Repository URL

After creating, GitHub will show you a URL like:
- `https://github.com/YOUR_USERNAME/blender-geometry-nodes-configurator.git`

## Step 3: Run These Commands

Replace `YOUR_USERNAME` with your actual GitHub username:

```bash
git remote add origin https://github.com/YOUR_USERNAME/blender-geometry-nodes-configurator.git
git branch -M main
git push -u origin main
```

## Alternative: If you already have a repository

Just run:
```bash
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```

## Done! 🎉

Your code is now on GitHub!

