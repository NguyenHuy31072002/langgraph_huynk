from langchain_community.embeddings import SentenceTransformerEmbeddings
# # Embeddings
# class EmbeddingsWrapper:
#     def __init__(self, embeddings):
#         self.embeddings = embeddings
    
#     def encode(self, texts):
#         return self.embeddings.embed_documents(texts)



from typing import List
class EmbeddingsWrapper:
    def __init__(self, base_embedder):
        self.embedder = base_embedder

    def encode(self, texts: List[str]):
        return self.embedder.embed_documents(texts)  # hoặc embed_query nếu bạn muốn dùng 1 query
