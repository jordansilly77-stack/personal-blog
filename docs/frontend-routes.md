# 前端页面与路由设计

技术栈：Vue 3 + Vite + Pinia + Vue Router

---

## 路由总览

| 路由 | 组件 | 访问权限 | 说明 |
|------|------|---------|------|
| `/` | `Home.vue` | 公开 | 首页，最新文章列表 |
| `/posts/:slug` | `PostDetail.vue` | 公开 | 文章详情 + 评论区 |
| `/tags` | `TagList.vue` | 公开 | 所有标签云 |
| `/tags/:slug` | `TagPosts.vue` | 公开 | 某标签下的文章列表 |
| `/search` | `Search.vue` | 公开 | 关键词搜索结果 |
| `/about` | `About.vue` | 公开 | 关于页（静态） |
| `/login` | `Login.vue` | 未登录可访问 | 登录表单 |
| `/register` | `Register.vue` | 未登录可访问 | 注册表单 |
| `/profile` | `Profile.vue` | 需登录 | 个人设置（资料/密码） |
| `/admin` | `admin/Dashboard.vue` | 需 admin | 管理后台首页，数据概览 |
| `/admin/posts` | `admin/PostList.vue` | 需 admin | 文章管理列表 |
| `/admin/posts/new` | `admin/PostEditor.vue` | 需 admin | 新建文章 |
| `/admin/posts/:id/edit` | `admin/PostEditor.vue` | 需 admin | 编辑文章 |
| `/admin/comments` | `admin/CommentList.vue` | 需 admin | 评论审核管理 |
| `/admin/tags` | `admin/TagManager.vue` | 需 admin | 标签管理 |

---

## 路由守卫逻辑

```
beforeEach:
  ├── 路由需要登录 & 未登录 → 跳转 /login（保存 redirect 参数）
  ├── 路由需要 admin & 非 admin → 跳转 /（首页）
  └── 访问 /login 或 /register & 已登录 → 跳转 /
```

---

## 页面功能说明

### 公开页面

**`/` 首页**
- 文章卡片列表（标题、摘要、标签、日期、阅读数）
- 分页组件
- 侧边栏：标签云、最新文章

**`/posts/:slug` 文章详情**
- Markdown 渲染（使用 marked.js 或 markdown-it）
- 代码高亮（highlight.js）
- 评论区（树形展示，支持回复）
- 相关文章推荐（同标签）

**`/tags` 标签列表**
- 标签云，按文章数量排序
- 点击跳转到该标签文章列表

**`/tags/:slug` 标签文章**
- 同首页文章列表，带标签过滤

**`/search` 搜索**
- URL 参数 `?q=关键词`
- 高亮匹配文字

---

### 认证页面

**`/login` 登录**
- 邮箱 + 密码表单
- 登录后跳转回 redirect 或首页
- Token 存入 Pinia store + localStorage

**`/register` 注册**
- 用户名 + 邮箱 + 密码表单
- 注册后自动登录

**`/profile` 个人设置**
- Tab 切换：基本资料 / 修改密码

---

### 管理后台（`/admin/*`）

**`/admin` Dashboard**
- 文章总数、评论总数、总阅读数
- 最近文章、待审核评论数

**`/admin/posts` 文章列表**
- 草稿 / 已发布 Tab 切换
- 搜索、排序（时间/阅读数）
- 操作：编辑、删除、切换发布状态

**`/admin/posts/new` 和 `/admin/posts/:id/edit` 编辑器**
- 左右分栏：Markdown 输入 + 实时预览
- 标签选择（多选）
- 封面图URL输入
- 摘要输入
- 发布 / 保存草稿按钮

**`/admin/comments` 评论管理**
- 列表含文章标题、评论内容、评论者
- 操作：删除（is_approved 默认已通过）

**`/admin/tags` 标签管理**
- 标签列表含文章数
- 新增（名称 + slug + 颜色）、删除

---

## 可复用组件清单

| 组件 | 功能 |
|------|------|
| `Navbar.vue` | 顶部导航，包含搜索框、用户菜单 |
| `PostCard.vue` | 文章卡片（列表页使用） |
| `TagBadge.vue` | 标签徽章，带颜色 |
| `CommentItem.vue` | 单条评论，递归渲染子评论 |
| `MarkdownEditor.vue` | 左右分栏 Markdown 编辑器 |
| `Pagination.vue` | 分页组件 |
| `EmptyState.vue` | 空状态占位图 |
| `ConfirmDialog.vue` | 删除二次确认弹窗 |

---

## Pinia Store 结构

| Store | 状态 | 说明 |
|-------|------|------|
| `auth.js` | user, token, isAdmin | 登录状态，持久化到 localStorage |
| `post.js` | 当前文章、列表缓存 | 减少重复请求 |

---

## 项目目录结构（前端部分）

```
frontend/
├── src/
│   ├── main.js
│   ├── router/
│   │   └── index.js          # 路由配置 + 守卫
│   ├── stores/
│   │   ├── auth.js
│   │   └── post.js
│   ├── api/
│   │   ├── client.js         # axios实例 + 请求/响应拦截器
│   │   ├── auth.js
│   │   ├── posts.js
│   │   ├── comments.js
│   │   └── tags.js
│   ├── views/
│   │   ├── Home.vue
│   │   ├── PostDetail.vue
│   │   ├── TagList.vue
│   │   ├── TagPosts.vue
│   │   ├── Search.vue
│   │   ├── About.vue
│   │   ├── Login.vue
│   │   ├── Register.vue
│   │   ├── Profile.vue
│   │   └── admin/
│   │       ├── Dashboard.vue
│   │       ├── PostList.vue
│   │       ├── PostEditor.vue
│   │       ├── CommentList.vue
│   │       └── TagManager.vue
│   └── components/
│       ├── Navbar.vue
│       ├── PostCard.vue
│       ├── TagBadge.vue
│       ├── CommentItem.vue
│       ├── MarkdownEditor.vue
│       ├── Pagination.vue
│       ├── EmptyState.vue
│       └── ConfirmDialog.vue
├── index.html
├── vite.config.js
└── package.json
```
