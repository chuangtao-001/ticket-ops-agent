"""
测试 llm.py 的模型工厂：
- get_embedding() 用 OpenAIEmbeddings 对接 Ollama，正确传递 base_url / api_key
- 关键回归点：check_embedding_ctx_length 必须为 False，否则 Ollama 返回 400
- get_llm() 用 ChatOpenAI，正确传递 DeepSeek 的 base_url / model

全程 Mock，不连真实 Ollama / DeepSeek。
"""
import pytest

import app.llm as llm


class FakeEmbedding:
    """假装是 OpenAIEmbeddings，记录构造参数，返回固定维度向量。"""

    def __init__(self, **kwargs):
        self.kwargs = kwargs

    def embed_query(self, text):
        return [0.1] * 1024


class FakeChatModel:
    def __init__(self, **kwargs):
        self.kwargs = kwargs


@pytest.fixture(autouse=True)
def clear_cache():
    """get_embedding/get_llm 带 lru_cache，每个用例前清掉，避免串味。"""
    llm.get_embedding.cache_clear()
    llm.get_llm.cache_clear()
    yield
    llm.get_embedding.cache_clear()
    llm.get_llm.cache_clear()


def test_get_embedding_dimension(monkeypatch):
    """嵌入向量维度 = 1024（与 vector_store.VECTOR_DIM 一致）。"""
    monkeypatch.setattr(llm, "OpenAIEmbeddings", FakeEmbedding)
    emb = llm.get_embedding()
    vec = emb.embed_query("测试文本")
    assert len(vec) == 1024


def test_get_embedding_passes_ollama_config(monkeypatch):
    """验证把 Ollama 的 base_url / model / api_key 正确传给 OpenAIEmbeddings。"""
    monkeypatch.setattr(llm, "OpenAIEmbeddings", FakeEmbedding)
    emb = llm.get_embedding()
    assert emb.kwargs["model"] == "qwen3-embedding:0.6b"
    assert emb.kwargs["base_url"] == "http://localhost:11434/v1"
    assert emb.kwargs["api_key"] == "ollama"


def test_embedding_disables_token_length_check(monkeypatch):
    """回归点：check_embedding_ctx_length=False，否则 Ollama 报 400 invalid input type。"""
    monkeypatch.setattr(llm, "OpenAIEmbeddings", FakeEmbedding)
    emb = llm.get_embedding()
    assert emb.kwargs["check_embedding_ctx_length"] is False


def test_get_llm_passes_deepseek_config(monkeypatch):
    """验证 ChatOpenAI 用的是 DeepSeek 的 base_url 和 model。"""
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    monkeypatch.setenv("LLM_MODEL", "deepseek-flash")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.2")
    monkeypatch.setattr(llm, "ChatOpenAI", FakeChatModel)
    model = llm.get_llm()
    assert model.kwargs["base_url"] == "https://api.deepseek.com"
    assert model.kwargs["model"] == "deepseek-flash"
    assert model.kwargs["api_key"] == "sk-test"


def test_get_embedding_is_cached(monkeypatch):
    """嵌入模型加载昂贵，验证 lru_cache 生效（同一实例被复用）。"""
    monkeypatch.setattr(llm, "OpenAIEmbeddings", FakeEmbedding)
    assert llm.get_embedding() is llm.get_embedding()
