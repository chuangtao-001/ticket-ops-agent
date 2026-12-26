"""
会话存储 —— 多轮对话上下文的持久化

设计目标（面试可讲）：
1. 默认用 Redis + TTL 存会话历史：进程重启不丢、过期自动清理，
   解决之前"无界内存字典 + 重启即失"的问题。
2. 内存降级：Redis 连不上时回退到进程内字典，保证服务不因 Redis 缺失而崩溃
   （并打 warning 日志，方便发现问题）。
3. 消息序列化：LangChain 的 BaseMessage 有 .model_dump()/.model_validate()，
   转成 dict 存 JSON，读取时再还原回消息对象。

环境变量：
- REDIS_HOST / REDIS_PORT / REDIS_PASSWORD：Redis 连接信息（默认 127.0.0.1:6379，无密码）
- SESSION_TTL：会话过期秒数（默认 1800 = 30 分钟）
"""
from __future__ import annotations

import json
import logging
import os
import threading
from typing import Dict, List

from langchain_core.messages import BaseMessage

logger = logging.getLogger(__name__)

SESSION_TTL = int(os.getenv("SESSION_TTL", "1800"))

# 内存降级用的进程内字典（无界只是降级兜底，正常走 Redis）
_fallback: Dict[str, List[dict]] = {}
_fallback_lock = threading.Lock()

# Redis 客户端：惰性初始化 + 单例缓存，避免每个请求都建连接
_redis = None
_redis_checked = False


def _get_redis():
    """惰性获取 Redis 客户端；连不上返回 None（触发内存降级）。"""
    global _redis, _redis_checked
    if _redis_checked:
        return _redis
    _redis_checked = True
    try:
        import redis
        host = os.getenv("REDIS_HOST", "127.0.0.1")
        port = int(os.getenv("REDIS_PORT", "6379"))
        password = os.getenv("REDIS_PASSWORD", "")
        client = redis.Redis(host=host, port=port, password=password or None,
                             socket_connect_timeout=2, decode_responses=True,
                             protocol=2)  # 兼容老版/代理 Redis，避免 RESP3 握手失败
        client.ping()  # 立即验证连接，失败则降级
        _redis = client
        logger.info("会话存储使用 Redis：%s:%s", host, port)
    except Exception as e:
        _redis = None
        logger.warning("Redis 不可用（%s），会话存储降级为进程内内存（重启会丢失）", e)
    return _redis


def _key(session_id: str) -> str:
    return f"chat:session:{session_id}"


def _serialize(messages: List[BaseMessage]) -> str:
    return json.dumps([m.model_dump() for m in messages], ensure_ascii=False)


def _deserialize(raw: str) -> List[BaseMessage]:
    data = json.loads(raw)
    messages: List[BaseMessage] = []
    for item in data:
        messages.append(BaseMessage.model_validate(item))
    return messages


def get_history(session_id: str) -> List[BaseMessage]:
    """读取会话历史（可能为空列表）。"""
    r = _get_redis()
    if r is not None:
        try:
            raw = r.get(_key(session_id))
            if raw:
                return _deserialize(raw)
        except Exception as e:
            logger.warning("从 Redis 读会话失败，回退内存：%s", e)
    with _fallback_lock:
        return [BaseMessage.model_validate(m) for m in _fallback.get(session_id, [])]


def append_history(session_id: str, messages: List[BaseMessage]) -> None:
    """追加会话消息，并刷新 TTL。"""
    r = _get_redis()
    if r is not None:
        try:
            key = _key(session_id)
            # 读旧值（若 Redis 里已有），拼上新消息，写回并设 TTL
            raw = r.get(key)
            existing = json.loads(raw) if raw else []
            existing.extend([m.model_dump() for m in messages])
            r.set(key, json.dumps(existing, ensure_ascii=False), ex=SESSION_TTL)
            return
        except Exception as e:
            logger.warning("写 Redis 会话失败，回退内存：%s", e)
    with _fallback_lock:
        buf = _fallback.setdefault(session_id, [])
        buf.extend([m.model_dump() for m in messages])
