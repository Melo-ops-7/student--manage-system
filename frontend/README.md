# 学生管理信息系统 · 前端（Vue 3 + Vite）

面向学生管理信息系统 FastAPI 后端的浅色管理前端，包含登录页、系统首页、全局总览、学生/班级/成绩/就业/教师 5 大业务模块及 8 张决策报表。

## 开发与构建

```bash
npm install
npm run dev      # 本地开发（默认 5173 端口，自动代理 /api -> http://127.0.0.1:8000）
npm run build    # 生产构建，输出至 dist/
npm run preview  # 预览构建产物
```

## 目录结构

```text
frontend/
├── public/brand/        # 通用几何图标（SVG）
└── src/
    ├── api/             # Axios 封装（自动注入 JWT Bearer Token，401 自动跳转登录）
    ├── stores/          # Pinia 状态管理（auth 认证状态、reference 共享字典缓存）
    ├── layouts/         # AppShell 控制台主布局（通过 /health 探测后端状态）
    ├── components/      # DataTable、Pager、Modal、EChart、KpiCard、Icon、ToastHost、ConfirmHost
    ├── router/          # Vue Router 路由配置与鉴权守卫
    ├── styles/          # 全局样式与主题变量
    └── views/           # Login、Home、Overview、Students、Classes、Scores、Employments、Teachers、Statistics
```
