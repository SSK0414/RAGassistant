import argparse
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import OllamaLLM

from embeddings import get_embedding_function


BASE_DIR = Path(__file__).resolve().parent
CHROMA_PATH = str(BASE_DIR / "chroma")

PROMPT_TEMPLATE = """
Answer the question based only on the following context:

{context}

---

Answer the question based on the above context: {question}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query_text", type=str, help="The query text.")
    parser.add_argument(
        "--source-contains",
        type=str,
        default=None,
        help="Only use chunks whose metadata source contains this substring (e.g. 'monopoly.pdf').",
    )
    args = parser.parse_args()
    query_rag(args.query_text, source_contains=args.source_contains)


def query_rag(query_text: str, source_contains: str | None = None):
    db = Chroma(persist_directory=CHROMA_PATH, embedding_function=get_embedding_function())

    results = db.similarity_search_with_score(query_text, k=20)
    if source_contains:
        results = [(d, s) for (d, s) in results if source_contains in ((d.metadata or {}).get("source") or "")]
        results = results[:5]
    else:
        results = results[:5]

    if not results:
        print(
            f"No results found. Is the database populated at {CHROMA_PATH}? "
            f"Try running: python3 ingest.py --reset"
        )
        if source_contains:
            print(f"Also: no chunks matched --source-contains={source_contains!r}")
        return ""

    context_text = "\n\n---\n\n".join([doc.page_content for doc, _score in results])
    prompt = ChatPromptTemplate.from_template(PROMPT_TEMPLATE).format(
        context=context_text, question=query_text
    )

    response_text = OllamaLLM(model="deepseek-r1:latest").invoke(prompt)

    sources = []
    for doc, score in results:
        meta = doc.metadata or {}
        sources.append(
            {
                "source": meta.get("source"),
                "page": meta.get("page"),
                "chunk_id": meta.get("id"),
                "score": score,
            }
        )

    print(f"Response: {response_text}\nSources: {sources}")
    return response_text


if __name__ == "__main__":
    main()

