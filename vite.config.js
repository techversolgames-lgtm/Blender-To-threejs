import { defineConfig } from 'vite';
import { readFileSync, statSync } from 'fs';
import { join } from 'path';

export default defineConfig({
  server: {
    port: 5173,
    open: true
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets'
  },
  // Custom plugin to serve generated folder
  plugins: [
    {
      name: 'serve-generated',
      configureServer(server) {
        server.middlewares.use('/generated', (req, res, next) => {
          const filename = req.url.split('?')[0]; // Remove query params
          const filePath = join(process.cwd(), 'generated', filename);
          try {
            const stats = statSync(filePath);
            if (stats.isFile()) {
              res.setHeader('Content-Type', 'model/gltf-binary');
              res.setHeader('Access-Control-Allow-Origin', '*');
              const fileContent = readFileSync(filePath);
              res.end(fileContent);
            } else {
              res.statusCode = 404;
              res.end('File not found');
            }
          } catch (e) {
            res.statusCode = 404;
            res.end('File not found');
          }
        });
      }
    }
  ]
});



