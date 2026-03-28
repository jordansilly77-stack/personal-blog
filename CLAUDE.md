# 个人博客项目规则

## 技术栈
- 后端：Python 3.12 + FastAPI + SQLAlchemy 2.0
- 前端：Vue 3 + Vite + Pinia
- 数据库：SQLite
- 认证：JWT (python-jose + passlib)

## 代码规范
- 中文回复，中文注释
- PEP 8规范，函数必须有docstring
- 统一响应格式：{"code": 200, "data": ..., "message": ""}
- 关键操作打印日志

## 流程
- 复杂需求先讨论方案
- 垂直切分：每次完成一个完整功能
- 每完成一个功能：生成测试 → 运行测试 → 提醒commit
