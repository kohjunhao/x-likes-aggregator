"""Parse likes.js files and create embeddings in ChromaDB."""

import json
import re
import sys
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions


def parse_likes_js(file_path: Path) -> list[dict]:
    """Parse a Twitter likes.js export file."""
    content = file_path.read_text(encoding="utf-8")

    # Remove the JavaScript variable assignment: window.YTD.like.part0 =
    json_match = re.search(r"=\s*(\[.*\])", content, re.DOTALL)
    if not json_match:
        raise ValueError(f"Could not parse {file_path}")

    data = json.loads(json_match.group(1))

    likes = []
    for item in data:
        like = item.get("like", {})
        if like.get("tweetId") and like.get("fullText"):
            likes.append(
                {
                    "tweet_id": like["tweetId"],
                    "text": like["fullText"],
                    "url": f"https://twitter.com/i/web/status/{like['tweetId']}",
                    "source_file": file_path.name,
                }
            )
    return likes


def ingest_likes(data_dir: Path, db_path: Path, force_reindex: bool = False) -> int:
    """Ingest all likes.js files into ChromaDB."""
    likes_files = list(data_dir.glob("like*.js"))
    if not likes_files:
        print("No like*.js files found")
        return 0

    all_likes = []
    for f in likes_files:
        print(f"Parsing {f.name}...")
        likes = parse_likes_js(f)
        print(f"  Found {len(likes)} likes")
        all_likes.extend(likes)

    seen = set()
    unique_likes = []
    for like in all_likes:
        if like["tweet_id"] not in seen:
            seen.add(like["tweet_id"])
            unique_likes.append(like)

    print(f"Total unique likes: {len(unique_likes)}")

    client = chromadb.PersistentClient(path=str(db_path))
    embedding_fn = embedding_functions.DefaultEmbeddingFunction()

    if force_reindex:
        try:
            client.delete_collection("likes")
        except Exception:
            pass

    try:
        collection = client.get_collection(
            name="likes", embedding_function=embedding_fn
        )
        existing_ids = set(collection.get()["ids"])
        print(f"Found existing collection with {len(existing_ids)} items")
    except Exception:
        collection = client.create_collection(
            name="likes",
            embedding_function=embedding_fn,
            metadata={"description": "Twitter/X likes"},
        )
        existing_ids = set()
        print("Created new collection")

    new_likes = [like for like in unique_likes if like["tweet_id"] not in existing_ids]
    if not new_likes:
        print("✓ All likes already indexed")
        return len(unique_likes)

    print(f"Adding {len(new_likes)} new likes...")

    batch_size = 500
    total_batches = (len(new_likes) - 1) // batch_size + 1
    for i in range(0, len(new_likes), batch_size):
        batch = new_likes[i : i + batch_size]
        batch_num = i // batch_size + 1
        print(f"Embedding batch {batch_num}/{total_batches}... ", end="", flush=True)

        collection.add(
            ids=[like["tweet_id"] for like in batch],
            documents=[like["text"] for like in batch],
            metadatas=[
                {"url": like["url"], "source_file": like["source_file"]}
                for like in batch
            ],
        )
        print("✓")

    print(f"✓ Ingested {len(unique_likes)} total likes into ChromaDB at {db_path}")
    return len(unique_likes)


if __name__ == "__main__":
    project_root = Path(__file__).parent.parent
    ingest_likes(project_root, project_root / "data" / "chroma")
