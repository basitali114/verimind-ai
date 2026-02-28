from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
from typing import List

_model = SentenceTransformer("all-MiniLM-L6-v2")

# Seed knowledge base — expanded for richer grounding
_documents = [
    "AI hallucination is a well-documented phenomenon in large language models where the model generates plausible but factually incorrect information.",
    "Bias in AI systems originates from biased training data, skewed labeling, and under-representation of minority groups in datasets.",
    "Retrieval-Augmented Generation (RAG) improves factual grounding by providing real context to language models before generating responses.",
    "Large language models like GPT, Gemini, and Claude are trained on massive datasets and can perform a wide variety of language tasks.",
    "AI safety research focuses on aligning AI behavior with human values and preventing harmful or unintended outputs.",
    "Fact-checking AI responses against authoritative sources is critical in high-stakes domains like healthcare, law, and finance.",
    "Confidence calibration in AI refers to whether the model's expressed certainty matches the actual likelihood of being correct.",
    "Enterprise AI compliance requires detailed audit trails, explainability, and controlled deployment environments.",
    "Transformer architecture, introduced in the 2017 paper 'Attention is All You Need', forms the basis of modern LLMs.",
    "AI risk assessment evaluates potential harms from model outputs including legal liability, reputational damage, and safety risks.",
    "Few-shot and zero-shot learning allow language models to generalize to new tasks without task-specific training data.",
    "Natural Language Processing (NLP) is the field of AI focused on enabling computers to understand and generate human language.",
    "Prompt engineering is the practice of designing inputs to guide AI models towards producing desired outputs.",
    "Data privacy regulations like GDPR and CCPA impose strict restrictions on how AI systems collect, store, and use personal data.",
    "Model fine-tuning adapts a pre-trained model to a specific domain or task using targeted datasets.",
    "Vector databases store high-dimensional embeddings and support efficient similarity search for RAG pipelines.",
    "Semantic search uses meaning-based embeddings rather than keyword matching to find relevant documents.",
    "Explainable AI (XAI) provides interpretable reasoning behind model predictions, essential for regulated industries.",
    "AI governance frameworks define policies and standards for responsible AI development and deployment.",
    "Multi-agent AI systems use specialized agents with distinct roles to accomplish complex reasoning tasks collaboratively.",
]

_embeddings = _model.encode(_documents)
_index = faiss.IndexFlatL2(_embeddings.shape[1])
_index.add(np.array(_embeddings))


def retrieve(query: str, k: int = 3) -> List[str]:
    """Return the k most relevant documents for the given query."""
    query_embedding = _model.encode([query])
    distances, indices = _index.search(np.array(query_embedding), k=k)
    return [_documents[i] for i in indices[0] if i < len(_documents)]
