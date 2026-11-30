# FastAPI 项目说明

## 1. 运行项目

```bash
# 激活虚拟环境
venv\Scripts\activate

# 启动开发服务器（支持热重载）
uvicorn main:app --reload
```

启动后可访问：
- **API 接口交互文档 (Swagger UI)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc 接口文档**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 2. 会员模块接口列表 (`/members`)

| 请求方法 | 路由路径 | 功能描述 | 请求体/请求头 | 权限要求 |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/members/register` | **会员注册** | `MemberRegister` (用户名、密码、昵称等) | 公开 |
| `POST` | `/members/login` | **会员登录获取Token** | `MemberLogin` (用户名、密码) | 公开 |
| `GET` | `/members/me` | **获取当前登录会员资料** | 请求头 `token: <你的Token>` | **需要登录 (依赖注入)** |
| `POST` | `/members/` | **添加会员** (后台) | `MemberCreate` (可指定启用状态) | 公开/管理员 |
| `PUT` | `/members/{member_id}` | **编辑会员** | 路径参数 + `MemberUpdate` | 公开 |
| `DELETE` | `/members/{member_id}` | **删除会员** | 路径参数 `member_id` + 请求头 `token` | **需要登录 (依赖注入)** |
| `GET` | `/members/` | **会员列表查询** | 查询参数 `skip`、`limit`、`keyword` | 公开 |
| `GET` | `/members/{member_id}` | **会员详情查询** | 路径参数 `member_id` | 公开 |

---

## 3. 项目分层结构

```
fastAPI/
├── schema/                 # 接口数据校验模型层 (Pydantic Schema)
│   ├── __init__.py
│   └── member.py           # 会员请求/响应/登录模型定义
├── model/                  # 数据库表模型层 (ORM Model)
│   └── __init__.py         # 预留存放后续数据库 ORM 模型
├── service/                # 业务逻辑层
│   ├── __init__.py
│   └── member.py           # 会员增删改查、登录逻辑
├── router/                 # 路由控制层
│   ├── __init__.py         # 导出路由
│   └── memberRouter.py     # 会员路由定义
├── middle/                 # 中间件与依赖注入层
│   ├── __init__.py
│   └── dependencies.py     # 依赖注入鉴权门禁（校验是否登录）
├── main.py                 # FastAPI 入口文件，挂载路由
└── fastapi.md              # 项目与接口使用说明
```
