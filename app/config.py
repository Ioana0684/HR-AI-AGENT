from llama_index.core import Settings
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding

def init_llamaindex():
    Settings.llm = Ollama(model="llama3.2:1b", temperature=0.0, request_timeout=300.0)
    Settings.embed_model = OllamaEmbedding(model_name="nomic-embed-text", request_timeout=300.0)



