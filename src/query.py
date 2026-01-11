"""Query the likes database."""

from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions


def search_likes(
    query: str, n_results: int = 10, db_path: Path | None = None
) -> list[dict]:
    """
    Search likes using semantic similarity.

    Returns a list of matches with text, url, and relevance score.
    """
    if db_path is None:
        db_path = Path(__file__).parent.parent / "data" / "chroma"

    client = chromadb.PersistentClient(path=str(db_path))
    embedding_fn = embedding_functions.DefaultEmbeddingFunction()

    collection = client.get_collection(name="likes", embedding_function=embedding_fn)

    results = collection.query(query_texts=[query], n_results=n_results)

    matches = []
    for i, doc in enumerate(results["documents"][0]):
        metadata = results["metadatas"][0][i]
        distance = results["distances"][0][i] if results["distances"] else None

        matches.append(
            {
                "text": doc,
                "url": metadata.get("url", ""),
                "source_file": metadata.get("source_file", ""),
                "tweet_id": results["ids"][0][i],
                "distance": distance,
            }
        )

    return matches


def format_results(matches: list[dict]) -> str:
    """Format search results for display."""
    if not matches:
        return "No matches found."

    lines = []
    for i, m in enumerate(matches, 1):
        lines.append(f"## {i}. Tweet [{m['tweet_id']}]({m['url']})")
        lines.append(f"**Source:** {m['source_file']}")
        if m["distance"] is not None:
            # Convert L2 distance to similarity score (0-100%)
            # Lower distance = higher similarity. Use exponential decay.
            similarity = 100 / (1 + m["distance"])
            lines.append(f"**Relevance:** {similarity:.1f}%")
        lines.append(f"\n{m['text']}\n")
        lines.append("---")

    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "life hacks"
    print(f"Searching for: {query}\n")
    results = search_likes(query)
    print(format_results(results))
