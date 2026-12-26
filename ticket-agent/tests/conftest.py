"""pytest 全局配置：确保从任意目录 pytest 都能 import app.*，并注入测试用环境变量。"""
import os
import sys
from pathlib import Path

# 把 ticket-agent 根目录加入 sys.path（tests/ 运行时的父目录）
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# 测试用环境变量：在 import app.* 之前设置，避免依赖真实 .env / Ollama / DeepSeek
os.environ.setdefault("EMBEDDING_MODEL", "qwen3-embedding:0.6b")
os.environ.setdefault("EMBEDDING_BASE_URL", "http://localhost:11434/v1")
os.environ.setdefault("EMBEDDING_API_KEY", "ollama")
os.environ.setdefault("KNOWLEDGE_MIN_SCORE", "0.5")
os.environ.setdefault("MILVUS_KNOWLEDGE", "knowledge")
os.environ.setdefault("MILVUS_TICKET", "ticket")
os.environ.setdefault("SPRING_BOOT_BASE_URL", "http://localhost:8080")
os.environ.setdefault("AGENT_TOKEN", "test-token")
