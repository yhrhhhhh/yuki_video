# AI Content Pipeline

面向企业内容生产的前后端单仓骨架，当前聚焦以下流程：

1. 选择公司信息。
2. 输入脚本创意。
3. 生成 5 个脚本候选并支持换一批。
4. 选中一个候选进入编辑。
5. 发起图片或视频生成任务。

## 目录结构

```text
backend/
  app/
    api/             # 路由与接口层
    core/            # 配置与基础设施
    db/              # 数据库连接
    domain/          # 枚举与领域常量
    integrations/    # 第三方供应商适配层
    repositories/    # 数据访问层
    schemas/         # 请求/响应模型
    services/        # 业务编排层
frontend/
  src/
    api/             # 前端请求封装
    components/      # 业务组件
    router/          # 路由
    types/           # 类型定义
    views/           # 页面级容器
```

## 当前接口

### 公司

- `GET /api/v1/companies`

### 脚本生成

- `POST /api/v1/script-generation/batches`
- `POST /api/v1/script-generation/batches/refresh`

### 脚本文档

- `POST /api/v1/script-documents`
- `GET /api/v1/script-documents/{document_id}`
- `POST /api/v1/script-documents/{document_id}/versions`

### 媒体任务

- `POST /api/v1/media-tasks`
- `GET /api/v1/media-tasks/{task_id}`

## 运行

### 后端

```bash
cd backend
cp .env.example .env
pip install -r requirements.txt
uvicorn app.main:app --reload
```

### 数据库迁移

```bash
cd backend
cp .env.example .env
alembic upgrade head
```

### 可选 Demo 数据

```bash
cd backend
python -m app.db.seed_demo_data
```

### 前端

```bash
cd frontend
cp .env.example .env
npm install
npm run dev
```

开发模式下，前端默认直接请求 `http://localhost:8000/api/v1`。

### Docker

```bash
cp .env.example .env
docker compose up --build
```

Docker 模式下会启动 `frontend`、`backend`、`db` 三个服务。

首次运行前请先按需填写根目录和 `backend/.env` 中的密钥与数据库连接信息，不要将真实 `.env` 文件提交到 Git。

- 前端暴露端口 `8080`
- PostgreSQL 暴露端口 `5432`
- 后端启动前会自动执行 `alembic upgrade head`

浏览器访问 `http://localhost:8080`，前端页面和 `/api/*` 请求都先进入 nginx，再由 nginx 转发到后端容器。
如需联调数据库，可通过 `localhost:5432` 连接到 PostgreSQL。
