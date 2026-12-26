# IT 运维智能工单 Agent 系统

一个跨栈全栈项目：员工提交运维故障工单，AI Agent 自动分析并检索知识库/历史工单给出处理建议，管理员处理后回写向量库形成闭环。

## 技术栈

| 层 | 技术 |
|---|---|
| 前端 | Vue 3 + Vite + Element Plus |
| 业务后端 | Spring Boot 3.2 + MyBatis-Plus + Sa-Token + MySQL |
| AI Agent | Python + FastAPI + LangChain（Tool Calling） |
| 大模型 | DeepSeek（OpenAI 兼容协议） |
| 向量模型 | 本地 Ollama · qwen3-embedding:0.6b（1024 维） |
| 向量库 | Milvus 3.0（知识库 / 工单两个集合） |
| 管理工具 | Attu 3.0（Milvus Web UI） |
| 部署 | Docker Compose（Milvus / etcd / MinIO / Attu / PostgreSQL） |

## 架构与数据流向

![三层架构图](docs/architecture.svg)

工单闭环：员工提交 → 后端落库(MySQL) → 调 Agent 分析 → Agent 检索 Milvus 相似工单/知识 → 建议回填 MySQL → 管理员处理 → 调 Agent 把处理结果同步进 Milvus（供后续检索）。

**三层职责边界**：

| 层 | 负责 | 不负责 |
|---|---|---|
| 前端 Vue | 交互、展示、登录态管理 | 业务规则、AI 逻辑 |
| 后端 Spring Boot | 鉴权、工单/知识库 CRUD、调 Agent | 向量检索、模型推理 |
| Agent Python | 检索增强(RAG)、LLM 分析、工具调用 | 持久化、用户会话 |

## 目录结构

```
ticket-ops-agent/
├── ticket-frontend/   # Vue 3 前端
├── ticket-backend/    # Spring Boot 业务后端
├── ticket-agent/      # Python AI Agent
│   ├── app/           # 主程序（llm / vector_store / tools / agent / chat_agent / routes）
│   ├── tests/         # pytest 测试（18 个用例）
│   ├── scripts/       # seed_data.py 种子数据脚本
│   └── .env           # 模型/向量库/服务地址配置（不入库）
├── docs/              # 架构图、演示截图、请求记录、init.sql、docker-compose.yml
└── README.md
```

## 环境与启动顺序

前置：JDK 17+、Node.js、Python 3.13、Docker Desktop、MySQL 8+（本机 3306）。

### 0. 配置环境变量（密钥不进代码库）

**Agent 侧**（`ticket-agent/.env`，已加入 `.gitignore`，模板见 `.env.example`）：

```bash
cd ticket-agent
cp .env.example .env   # 然后填入真实 DeepSeek Key、AGENT_TOKEN
```

**后端侧**（`ticket-backend/src/main/resources/application-local.yml`，已加入 `.gitignore`，模板见 `application-local.yml.example`）：

```bash
cp application-local.yml.example application-local.yml   # 填入 DB_PASSWORD、AGENT_TOKEN
```

> **关键**：`.env` 的 `AGENT_TOKEN` 必须与后端 `application-local.yml` 的 `agent.token` **完全一致**，
> 这是 Agent 调用后端时的内部信任令牌（`SaTokenConfig` 做原文比对），不一致会导致 Agent 调后端一律 401。

### 1. 基础设施（Milvus + Attu）

仓库提供了精简的本地编排文件 `docs/docker-compose.yml`（Milvus 3.0 standalone + etcd + MinIO + Attu 3.0），在项目根目录执行：

```bash
docker compose -f docs/docker-compose.yml up -d
```

启动后：Milvus `http://localhost:19530`，Attu `http://localhost:3000`。若已有自己的 Milvus 实例，只需保证版本兼容并把 `.env` 的 `MILVUS_HOST` 指过去即可。

> `docs/docker-compose.yml` 中 MinIO 的默认密码仅供本地演示；公网部署请通过 `MINIO_ROOT_PASSWORD` 环境变量覆盖。

### 2. MySQL

执行仓库自带的 `docs/init.sql` 建库建表（含演示账号，密码已用 BCrypt 哈希存储）：

```bash
mysql -u root -p < docs/init.sql
```

### 3. 启动服务

```bash
# Agent（务必用 uvicorn 模块模式，直接 python app/main.py 会找不到 app 包）
cd ticket-agent && .venv/Scripts/python.exe -m uvicorn app.main:app --port 8000

# 后端（激活 local profile，读取 application-local.yml）
cd ticket-backend && mvn spring-boot:run -Dspring-boot.run.profiles=local
# 或在 IDEA 运行配置里把 Active profiles 设为 local

# 前端
cd ticket-frontend && npm install && npm run dev   # http://localhost:5173
```

> 也可用环境变量直接注入后端：`DB_PASSWORD=xxx AGENT_TOKEN=yyy mvn spring-boot:run`。
> 非 Windows 环境把 `.venv/Scripts/python.exe` 换成 `.venv/bin/python`。

## 安全设计

- **密码 BCrypt 加密**：`t_user.password` 存 60 字符哈希（不可逆 + 随机盐），登录走 `BCryptPasswordEncoder.matches`，不再存明文。只引入 `spring-security-crypto`（避免与 Sa-Token 冲突）。
- **密钥环境变量化**：MySQL 密码、DeepSeek Key、`AGENT_TOKEN` 均通过 `.env` / `application-local.yml` 注入，`.gitignore` 已排除真实配置，仓库只留 `.example` 模板。
- **HTTP 语义正确**：未登录/无效 token 返回 **401**（而非 200 + body 里的 code），前端响应拦截器据此自动清除本地登录态并跳转登录页。

## 演示账号

| 账号 | 密码 | 角色 |
|---|---|---|
| employee | 123456 | 员工（提交工单） |
| employee2 | 123456 | 员工 |
| admin | admin123 | 管理员（处理工单、管理知识库） |

> 数据库里存的是 BCrypt 哈希（不可逆 + 随机盐），明文密码仅在上表与登录校验时出现，不会以明文落库。

## 测试

```bash
# 后端（12 个用例：登录 / 工单 CRUD / Service 逻辑）
cd ticket-backend && mvn test

# Agent（18 个用例：embedding 维度与配置 / 相似度阈值过滤 / SpringBoot 调用）
cd ticket-agent && .venv/Scripts/python.exe -m pytest tests/ -q
```

测试全部 Mock 外部依赖（MySQL / Milvus / Ollama / DeepSeek / SpringBoot HTTP），不需要真实服务即可运行。

## 种子数据

`ticket-agent/scripts/seed_data.py` 可复现地生成并导入演示数据：

```bash
cd ticket-agent
.venv/Scripts/python.exe scripts/seed_data.py              # MySQL + Milvus 全量导入
.venv/Scripts/python.exe scripts/seed_data.py --mysql-only  # 只写 MySQL
.venv/Scripts/python.exe scripts/seed_data.py --milvus-only # 只同步 Milvus
```

- 知识库 52 条：Excel 20 条真实条目 + 32 条扩展，覆盖 network/hardware/software/account 四类
- 工单 40 条：四种状态（PENDING/PROCESSING/RESOLVED/CLOSED）各 10 条
- 固定随机种子，结果可复现；item_id 与 MySQL 主键一一对应

## 完整演示流程

1. 用 `employee` 登录 → 提交一条故障工单（如「VPN 连接超时」）
2. 提交后 Agent 自动分析：检索相似历史工单 + 知识库建议，回填到工单详情
3. 用 `admin` 登录 → 工单列表筛选、查看详情、填写处理结果并设为 RESOLVED
4. 处理结果由 Agent 同步进 Milvus 向量库（Attu 中可看到向量更新）
5. 知识库管理：新增/删除知识条目，同步到 Milvus；再用员工提交相似问题验证 RAG 检索效果

## 演示截图与记录

真实跑通的端到端留痕见 `docs/` 目录：

- `00-login-page.png`：登录页（含演示账号提示）
- `01-ticket-list.png`：工单列表（42 条，四种状态、四类故障分布）
- `02-ticket-detail.png`：工单详情（DeepSeek 生成的 AI 建议 + 相似度 0.90 的历史工单与知识库参考，含处理结果）
- `DEMO.md`：完整请求/响应记录（登录 → 提交工单触发分析 → 管理员处理 → 列表筛选）

## 常见问题（FAQ）

**Q1：Agent 调后端报 401？**
`.env` 的 `AGENT_TOKEN` 与后端 `application-local.yml` 的 `agent.token` 不一致。两者必须逐字符相同（不要加 `Bearer ` 前缀，后端做原文比对）。

**Q2：登录明明密码对却提示失败？**
确认数据库 `t_user.password` 是 60 字符的 BCrypt 哈希（`$2a$...` 或 `$2b$...`）。若还是旧明文，重新执行 `docs/init.sql`，或手动 `ALTER TABLE t_user MODIFY password VARCHAR(100)` + 用 BCrypt 重新生成哈希。

**Q3：命令行 `python app/main.py` 报找不到 app 模块？**
要带包名用模块方式启动：`python -m uvicorn app.main:app`。IDEA 直接跑 `app/main.py` 能成是因为 IDE 把项目根加进了 `sys.path`。

**Q4：换 Embedding 模型后向量检索报维度不匹配？**
`qwen3-embedding:0.6b` 输出 1024 维，与 `vector_store.py` 的 `VECTOR_DIM` 必须一致。换模型时先确认维度，再改 `VECTOR_DIM` 并重建集合（旧集合维度不会自动变）。

**Q5：Ollama 返回 400 invalid input type？**
LangChain 的 `OpenAIEmbeddings` 默认会预切 token，需传 `check_embedding_ctx_length=False`（已在 `app/llm.py` 中处理）。

**Q6：Attu「数据浏览器」打不开？**
Attu 3.0 的 SSRF 防护会拦截它访问 Milvus 内部 IP。在 compose 的 attu 服务加 `ATTU_SSRF_ALLOWLIST=milvus` 并重建容器（仓库的 `docs/docker-compose.yml` 已包含该配置）。
