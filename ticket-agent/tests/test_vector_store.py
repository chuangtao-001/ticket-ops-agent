"""
测试 vector_store.py 的知识库相似度阈值过滤：
- KNOWLEDGE_MIN_SCORE 环境变量解析（含非法值兜底）
- MilvusStore.search() 过滤掉低于阈值的结果、保留高于阈值的
- 兼容 hit 结构：标量字段在 entity 里、score 在 hit 顶层

全程 Mock MilvusClient 和 Embedding，不连真实 Milvus / Ollama。
"""
import pytest

import app.vector_store as vs


class FakeEmbedding:
    def embed_query(self, text):
        return [0.0] * 1024


class FakeClient:
    """按预设 hits 返回检索结果，记录 search 调用的 limit。"""
    def __init__(self, hits):
        self._hits = hits
        self.search_kwargs = None

    def search(self, **kwargs):
        self.search_kwargs = kwargs
        return [self._hits]


def _make_store(hits):
    """绕过 __init__ 的 Milvus 连接，手动装配一个 store 用于测 search。"""
    store = vs.MilvusStore.__new__(vs.MilvusStore)
    store.collection_name = "knowledge"
    store._embedding = FakeEmbedding()
    store.client = FakeClient(hits)
    store._fields = ["item_id", "title", "content", "category"]
    return store


def _hit(score, item_id, title):
    return {
        "distance": score,
        "entity": {"item_id": item_id, "title": title, "content": "内容", "category": "network"},
    }


# ----------------------------------------------------------------------
# 环境变量解析
# ----------------------------------------------------------------------
def test_env_float_normal(monkeypatch):
    monkeypatch.setenv("KNOWLEDGE_SCORE_TEST", "0.55")
    assert vs._env_float("KNOWLEDGE_SCORE_TEST", 0.7) == 0.55


def test_env_float_invalid_falls_back(monkeypatch):
    monkeypatch.setenv("KNOWLEDGE_SCORE_TEST", "not-a-number")
    assert vs._env_float("KNOWLEDGE_SCORE_TEST", 0.7) == 0.7


# ----------------------------------------------------------------------
# search 过滤逻辑
# ----------------------------------------------------------------------
def test_search_filters_below_threshold():
    """低于 min_score 的命中被丢弃，高于的保留。"""
    hits = [
        _hit(0.9, 1, "高度相关"),
        _hit(0.4, 2, "低度相关"),
        _hit(0.6, 3, "中度相关"),
    ]
    store = _make_store(hits)
    results = store.search("测试", top_k=3, min_score=0.5)
    assert [r["item_id"] for r in results] == [1, 3]


def test_search_returns_empty_when_all_below_threshold():
    """全部低于阈值时返回空列表（上层据此回复"知识库没有找到相关内容"）。"""
    store = _make_store([_hit(0.3, 1, "弱相关")])
    assert store.search("测试", top_k=1, min_score=0.5) == []


def test_search_uses_limit_not_top_k(capsys):
    """回归点：pymilvus 只认 limit，传 top_k 会被静默忽略。"""
    store = _make_store([_hit(0.9, 1, "标题")])
    store.search("测试", top_k=7, min_score=0.5)
    assert store.client.search_kwargs["limit"] == 7
    assert "top_k" not in store.client.search_kwargs


def test_search_reads_fields_from_entity():
    """标量字段从 hit['entity'] 里取，不能从 hit 顶层取（否则全是 None）。"""
    store = _make_store([_hit(0.8, 42, "正确标题")])
    results = store.search("测试", top_k=1, min_score=0.5)
    assert results[0]["title"] == "正确标题"
    assert results[0]["item_id"] == 42
    assert results[0]["category"] == "network"


def test_vector_dim_matches_embedding():
    """维度常量必须与 Ollama qwen3-embedding 的 1024 维一致，否则建集合失败。"""
    assert vs.VECTOR_DIM == 1024
