# API 接口规范

技术栈：Python 3.12 + FastAPI
统一响应格式：`{"code": 200, "data": ..., "message": ""}`

---

## 认证说明

- 登录后返回 JWT Token
- 需认证接口在请求头携带：`Authorization: Bearer <token>`
- 需管理员权限接口另注明 `[admin]`

---

## 认证 `/api/auth`

### POST `/api/auth/register` 注册

**请求体**
```json
{
  "username": "string",
  "email": "string",
  "password": "string"
}
```

**响应**
```json
{
  "code": 200,
  "data": { "id": 1, "username": "string", "email": "string" },
  "message": "注册成功"
}
```

---

### POST `/api/auth/login` 登录

**请求体**
```json
{
  "email": "string",
  "password": "string"
}
```

**响应**
```json
{
  "code": 200,
  "data": {
    "access_token": "string",
    "token_type": "bearer",
    "user": { "id": 1, "username": "string", "is_admin": false }
  },
  "message": "登录成功"
}
```

---

### POST `/api/auth/refresh` 刷新 Token（需认证）

**响应**
```json
{
  "code": 200,
  "data": { "access_token": "string" },
  "message": "ok"
}
```

---

### GET `/api/auth/me` 当前用户信息（需认证）

**响应**
```json
{
  "code": 200,
  "data": {
    "id": 1, "username": "string", "email": "string",
    "avatar_url": "string", "bio": "string", "is_admin": false
  },
  "message": "ok"
}
```

---

## 文章 `/api/posts`

### GET `/api/posts` 文章列表

**查询参数**

| 参数 | 类型 | 说明 |
|------|------|------|
| page | int | 页码，默认 1 |
| size | int | 每页数量，默认 10 |
| tag | string | 按标签 slug 过滤 |
| q | string | 关键词搜索（标题+摘要） |
| status | string | draft / published，默认 published |

**响应**
```json
{
  "code": 200,
  "data": {
    "items": [
      {
        "id": 1, "title": "string", "slug": "string",
        "summary": "string", "cover_image": "string",
        "author": { "id": 1, "username": "string" },
        "tags": [{ "id": 1, "name": "string", "slug": "string", "color": "#hex" }],
        "view_count": 100, "published_at": "2026-01-01T00:00:00"
      }
    ],
    "total": 50, "page": 1, "size": 10, "pages": 5
  },
  "message": "ok"
}
```

---

### GET `/api/posts/{slug}` 文章详情

**响应**
```json
{
  "code": 200,
  "data": {
    "id": 1, "title": "string", "slug": "string",
    "summary": "string", "content": "markdown string",
    "cover_image": "string",
    "author": { "id": 1, "username": "string", "avatar_url": "string" },
    "tags": [...],
    "view_count": 100, "status": "published",
    "published_at": "2026-01-01T00:00:00", "updated_at": "2026-01-01T00:00:00"
  },
  "message": "ok"
}
```

> 每次请求自动 +1 `view_count`

---

### POST `/api/posts` 新建文章（需认证）

**请求体**
```json
{
  "title": "string",
  "slug": "string",
  "summary": "string",
  "content": "markdown string",
  "cover_image": "string",
  "status": "draft",
  "tag_ids": [1, 2]
}
```

---

### PUT `/api/posts/{id}` 更新文章（需认证，仅作者/admin）

**请求体**：同新建，所有字段可选

---

### DELETE `/api/posts/{id}` 删除文章（需认证，仅作者/admin）

---

### GET `/api/posts/{id}/comments` 文章评论列表

**响应**：树形结构，顶级评论包含 `replies` 数组

---

## 评论 `/api/comments`

### POST `/api/comments` 发表评论（需认证）

**请求体**
```json
{
  "post_id": 1,
  "content": "string",
  "parent_id": null
}
```

---

### DELETE `/api/comments/{id}` 删除评论（需认证，仅作者/admin）

---

### PUT `/api/comments/{id}/approve` 审核通过 [admin]

---

## 标签 `/api/tags`

### GET `/api/tags` 所有标签

**响应**
```json
{
  "code": 200,
  "data": [
    { "id": 1, "name": "Python", "slug": "python", "color": "#3b82f6", "post_count": 12 }
  ],
  "message": "ok"
}
```

---

### GET `/api/tags/{slug}/posts` 标签下的文章列表

查询参数同 `/api/posts`（分页）

---

### POST `/api/tags` 新建标签 [admin]

**请求体**
```json
{
  "name": "string",
  "slug": "string",
  "color": "#hex"
}
```

---

### DELETE `/api/tags/{id}` 删除标签 [admin]

---

## 用户 `/api/users`

### GET `/api/users/{id}` 用户公开信息

**响应**：返回 username、avatar_url、bio，不含邮箱和密码

---

### PUT `/api/users/me` 修改个人资料（需认证）

**请求体**
```json
{
  "username": "string",
  "avatar_url": "string",
  "bio": "string"
}
```

---

### PUT `/api/users/me/password` 修改密码（需认证）

**请求体**
```json
{
  "old_password": "string",
  "new_password": "string"
}
```

---

## 错误码说明

| code | 说明 |
|------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 / Token 无效 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 冲突（如用户名已存在） |
| 500 | 服务器内部错误 |
