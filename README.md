# FastAPI + Vue3 博客系统

这是一个前后端分离的博客系统示例，后端使用 FastAPI、SQLAlchemy Async 和 MySQL，前端使用 Vue3、Vite、Pinia、Vue Router 和 Vditor。

## 目录结构

```text
.
├── backend
│   ├── config.py            # 配置读取
│   ├── database.py          # SQLAlchemy Async 引擎和会话
│   ├── models.py            # ORM 模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── crud.py              # 数据库操作
│   ├── deps.py              # Depends 依赖注入和 JWT 当前用户
│   ├── main.py              # FastAPI 入口和 RESTful 路由
│   ├── create_tables.sql    # MySQL 建表 SQL
│   ├── requirements.txt
│   └── media                # 上传文件静态目录
└── frontend
    ├── src
    │   ├── api              # axios 请求封装
    │   ├── router           # Vue Router
    │   ├── stores           # Pinia
    │   ├── views            # Login/Admin/Editor/PostList/PostDetail
    │   ├── App.vue
    │   └── main.js
    ├── package.json
    └── vite.config.js
```

## 数据库建表逻辑

方式一：让后端启动时自动建表。默认 `AUTO_CREATE_TABLES=true`，启动 FastAPI 后会执行 `Base.metadata.create_all()`。

方式二：手动执行 SQL：

```bash
mysql -uroot -p < backend/create_tables.sql
```

主要表：

- `users`：用户、邮箱、密码哈希
- `categories`：文章分类
- `tags`：文章标签
- `posts`：文章 Markdown 内容，`content` 使用 `TEXT`
- `post_tags`：文章和标签多对多关联

## 后端启动

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --reload
```

默认后端地址是 `http://127.0.0.1:8000`，接口文档在 `http://127.0.0.1:8000/docs`。

`.env` 至少需要确认 MySQL 配置：

```env
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=123456
MYSQL_DATABASE=blog_db
SECRET_KEY=please-change-this-secret
```

## 前端启动

```bash
cd frontend
npm install
npm run dev
```

默认前端地址是 `http://127.0.0.1:5173`。Vite 已配置代理：

- `/api` -> `http://127.0.0.1:8000/api`
- `/media` -> `http://127.0.0.1:8000/media`

## 关键代码示例

后端数据库会话依赖使用 `Depends + yield`：

```python
async def get_db_session():
    async with AsyncSessionLocal() as session:
        yield session
```

JWT 登录返回 token：

```python
@api.post("/auth/login", response_model=Token)
async def login(user_in: UserLogin, db: AsyncSession = Depends(get_db)):
    user = await crud.authenticate_user(db, user_in.username, user_in.password)
    token = crud.create_access_token({"sub": user.username})
    return Token(access_token=token)
```

Vditor 上传接口返回兼容结构：

```json
{
  "code": 0,
  "msg": "",
  "data": {
    "errFiles": [],
    "succMap": {
      "demo.png": "/media/uploads/demo.png"
    }
  }
}
```

前端 axios 自动携带 token：

```js
http.interceptors.request.use((config) => {
  const token = localStorage.getItem('blog_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})
```

前端 Vditor 保存 Markdown：

```js
const payload = {
  title: form.title,
  content: editor.getValue(),
  published: form.published,
  category_id: form.category_id ? Number(form.category_id) : null,
  tag_ids: form.tag_ids.map(Number)
}
```

文章详情页使用 `Vditor.preview` 渲染 Markdown。

## 前后端联调流程

1. 打开 `http://127.0.0.1:5173/login`，注册并登录。
2. 登录成功后进入 `/admin`，先创建分类和标签。
3. 点击“新建文章”，在 Vditor 中编写 Markdown。
4. 在编辑器中拖入或粘贴图片，前端会请求 `POST /api/upload/images`，后端保存到 `backend/media/uploads`。
5. 保存文章，前端请求 `POST /api/posts`，后端将 Markdown 存入 MySQL。
6. 勾选“发布文章”后，首页 `/` 会通过 `GET /api/posts?published_only=true` 展示文章。
7. 进入文章详情页，前端调用 `GET /api/posts/{id}` 并使用 `Vditor.preview` 渲染 Markdown。

## 常用接口

```text
POST   /api/auth/register
POST   /api/auth/login
GET    /api/auth/me

GET    /api/posts
POST   /api/posts
GET    /api/posts/{id}
PUT    /api/posts/{id}
DELETE /api/posts/{id}

GET    /api/categories
POST   /api/categories
PUT    /api/categories/{id}
DELETE /api/categories/{id}

GET    /api/tags
POST   /api/tags
PUT    /api/tags/{id}
DELETE /api/tags/{id}

POST   /api/upload/images
```

## curl 联调示例

注册：

```bash
curl -X POST http://127.0.0.1:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"admin\",\"email\":\"admin@example.com\",\"password\":\"123456\"}"
```

登录并复制 `access_token`：

```bash
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\":\"admin\",\"password\":\"123456\"}"
```

创建文章：

```bash
curl -X POST http://127.0.0.1:8000/api/posts \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <access_token>" \
  -d "{\"title\":\"第一篇文章\",\"content\":\"# Hello\\n\\n这是一篇 Markdown 文章。\",\"published\":true,\"tag_ids\":[]}"
```

