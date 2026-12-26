from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
import os


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    return ChatOpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL"),
        model=os.getenv("LLM_MODEL"),
        temperature=os.getenv("LLM_TEMPERATURE")
    )


@lru_cache(maxsize=1)
def get_embedding() -> OpenAIEmbeddings:
    # 向量化走本机 Ollama 的 OpenAI 兼容接口 /v1/embeddings。
    # check_embedding_ctx_length 必须为 False：默认会先把文本切成 token id
    # 再传给接口，Ollama 不接受这种 input 格式，会返回 400 invalid input type。
    return OpenAIEmbeddings(
        model=os.getenv("EMBEDDING_MODEL"),
        base_url=os.getenv("EMBEDDING_BASE_URL"),
        api_key=os.getenv("EMBEDDING_API_KEY"),
        check_embedding_ctx_length=False,
    )
