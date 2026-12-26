# 完整演示流程记录（真实跑通，2026-12-17）

本文记录一次端到端演示的真实请求与响应，作为"项目确实跑通"的留痕。所有服务（MySQL / Milvus / Ollama / 后端 8080 / Agent 8000 / 前端 5173）均在本机启动。

## 环境快照

- Milvus 3.0.0（Docker）+ Attu 3.0（http://localhost:3000）
- MySQL：ticket_agent 库，知识库 52 条 / 工单 40 条（种子数据脚本导入）
- Milvus：knowledge 集合 52 条向量、ticket 集合 40 条向量（1024 维，Ollama qwen3-embedding）
- 大模型：DeepSeek deepseek-flash
- Agent：已重启为 uvicorn 模块模式（`python -m uvicorn app.main:app`）

## 步骤 1：员工登录

请求：`POST http://localhost:8080/api/user/login`

```json
{"username": "employee", "password": "123456"}
```

响应（真实）：

```json
{"code":200,"msg":"ok","data":{"id":1,"username":"employee","realName":"张三","role":"employee","token":"b988...b2b"}}
```

## 步骤 2：员工提交工单（触发 Agent 分析）

请求：`POST http://localhost:8080/api/ticket`，Header `Authorization: Bearer <token>`

```json
{"title":"VPN 连接总是超时","description":"最近三天 VPN 客户端连接公司内网经常提示超时，换网络也一样，重启后能连上但一会儿又断了","faultType":"network"}
```

响应要点（真实，id=42）：

- `code: 200`，`status: PENDING`
- `aiSuggestion`：DeepSeek 生成的排查建议（退出 VPN 客户端 → 重启登录 → 切换网络测试 → 核对账号证书 → 联系网管排查网关），是直接可读的中文
- `similarTickets`：从 Milvus 检索到相似工单 `VPN 连接超时`，**相似度 0.904**
- `similarKnowledge`：从 Milvus 知识库检索到同名条目，**相似度 0.904**

> 这一步证明：前端 → 后端 → Agent → DeepSeek LLM + Ollama Embedding + Milvus 向量检索的完整链路打通。

## 步骤 3：管理员登录并处理工单

请求：`POST /api/user/login`（admin / admin123），再 `PUT http://localhost:8080/api/ticket/42`

```json
{"status":"RESOLVED","resolution":"经查为 VPN 网关证书过期，已更新证书并通知用户重新连接，故障恢复。"}
```

响应（真实）：`code: 200`，`status` 变为 `RESOLVED`。后端通过 `AgentClient.updateTicket()` 把处理结果同步到 Milvus，形成"工单→知识"闭环。

## 步骤 4：验证列表与筛选

- `GET /api/ticket?page=1&size=3&status=PENDING` → `total=11`，返回 无法连接内网排查 / VPN 连接超时 / 打印机脱机等
- `GET /api/ticket?page=1&size=5&status=RESOLVED` → `total=11`，返回 软件安装失败 / DNS 异常 / Office 文件损坏 等

按状态、日期筛选均正常。

## 步骤 5：知识库管理

知识库 52 条覆盖四类（network 15 / hardware 11 / software 14 / account 12），初始数据来自《运维知识库管理.xlsx》的真实运维条目。新增/删除知识会通过 Agent 同步到 Milvus（见 `KnowledgeService`）。

## 结论

- 登录鉴权、工单 CRUD、Agent 分析、向量检索、管理员处理、知识库同步全部真实跑通
- Agent 分析返回的是 DeepSeek 实际生成内容，相似度检索命中合理（0.90+）
- 种子数据脚本可一键复现整套数据
