import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'node:path'

// 后端地址：默认 8000，可用 VITE_API_TARGET 覆盖（如后端在别的机器上）
const target = process.env.VITE_API_TARGET || 'http://127.0.0.1:8000'

// 监听地址：默认 0.0.0.0，同一局域网的其他电脑也能打开；
// 只想本机访问时用 VITE_HOST=127.0.0.1 npm run dev
const host = process.env.VITE_HOST || '0.0.0.0'

export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: { '@': path.resolve(process.cwd(), 'src') },
  },
  server: {
    port: 5173,
    host,
    proxy: {
      // 同源代理：浏览器只认 /api，转发到 FastAPI，前端不用改 baseURL，也不吃 CORS
      '/api': {
        target,
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/api/, ''),
      },
    },
  },
  // 构建后本地预览（npm run preview）也要能局域网访问并转发 /api
  preview: {
    port: 4173,
    host,
    proxy: {
      '/api': {
        target,
        changeOrigin: true,
        rewrite: (p) => p.replace(/^\/api/, ''),
      },
    },
  },
})
