# 数据库表结构设计

技术栈：SQLite + SQLAlchemy 2.0

---

## users 用户表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, 自增 | 主键 |
| username | VARCHAR(50) | UNIQUE, NOT NULL | 用户名 |
| email | VARCHAR(100) | UNIQUE, NOT NULL | 邮箱 |
| hashed_password | VARCHAR(255) | NOT NULL | 哈希密码 |
| avatar_url | VARCHAR(500) | NULL | 头像URL |
| bio | TEXT | NULL | 个人简介 |
| is_admin | BOOLEAN | DEFAULT FALSE | 是否管理员 |
| created_at | DATETIME | DEFAULT NOW | 注册时间 |

---

## posts 文章表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, 自增 | 主键 |
| title | VARCHAR(200) | NOT NULL | 标题 |
| slug | VARCHAR(200) | UNIQUE, NOT NULL | URL友好标识（如 my-first-post） |
| summary | TEXT | NULL | 摘要 |
| content | TEXT | NOT NULL | Markdown正文 |
| cover_image | VARCHAR(500) | NULL | 封面图URL |
| author_id | INTEGER | FK→users.id | 作者 |
| status | VARCHAR(20) | DEFAULT 'draft' | 状态：draft / published |
| view_count | INTEGER | DEFAULT 0 | 阅读数 |
| published_at | DATETIME | NULL | 发布时间 |
| created_at | DATETIME | DEFAULT NOW | 创建时间 |
| updated_at | DATETIME | DEFAULT NOW | 最后修改时间 |

---

## comments 评论表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, 自增 | 主键 |
| post_id | INTEGER | FK→posts.id | 所属文章 |
| author_id | INTEGER | FK→users.id | 评论者 |
| parent_id | INTEGER | FK→comments.id, NULL | 回复的父评论（NULL = 顶级评论） |
| content | TEXT | NOT NULL | 评论内容 |
| is_approved | BOOLEAN | DEFAULT TRUE | 是否审核通过 |
| created_at | DATETIME | DEFAULT NOW | 评论时间 |

---

## tags 标签表

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| id | INTEGER | PK, 自增 | 主键 |
| name | VARCHAR(50) | UNIQUE, NOT NULL | 标签名 |
| slug | VARCHAR(50) | UNIQUE, NOT NULL | URL标识 |
| color | VARCHAR(7) | DEFAULT '#6366f1' | 颜色（#hex格式） |

---

## post_tags 文章-标签关联表（多对多）

| 字段 | 类型 | 约束 | 说明 |
|------|------|------|------|
| post_id | INTEGER | FK→posts.id | 文章ID |
| tag_id | INTEGER | FK→tags.id | 标签ID |

> 联合主键：(post_id, tag_id)

---

## 关系图

```
users ──< posts >──< post_tags >── tags
              └──< comments
                       └── comments（自引用，回复）
```

---

## 注意事项

- `posts.slug` 一旦发布后不应修改，避免旧链接失效
- `comments.is_approved` 默认 TRUE（直接通过），管理员可手动关闭
- 初期用 `Base.metadata.create_all()` 建表，结构稳定后再引入 Alembic 迁移
