import csv
import json
from pathlib import Path

import chromadb
from chromadb.utils import embedding_functions

CATEGORIES = [
    "crypto-defi",
    "trading",
    "market-commentary",
    "mev",
    "airdrops",
    "security",
    "coding",
    "ai-ml",
    "tools",
    "macro",
    "books",
    "recommendations",
    "career",
    "productivity",
    "lifestyle",
    "philosophy",
    "business",
    "design",
    "social",
    "thread",
    "link-only",
    "unavailable",
    "other",
]


def categorize(text: str) -> str:
    t = text.lower()

    if "suspended account" in t or "unable to view" in t:
        return "unavailable"
    if len(t.strip()) < 20 or (t.startswith("https://t.co/") and len(t) < 50):
        return "link-only"

    if any(
        w in t
        for w in [
            "airdrop",
            "eligib",
            "snapshot",
            "retroactive",
            "claim your",
            "qualify for",
        ]
    ):
        return "airdrops"

    if any(
        w in t
        for w in [
            "mev",
            "flashbot",
            "sandwich",
            "frontrun",
            "arbitrage",
            "backrun",
            "searcher",
        ]
    ):
        return "mev"

    if any(
        w in t
        for w in [
            "hack",
            "exploit",
            "vulnerab",
            "audit",
            "rug",
            "scam",
            "drain",
            "attack",
            "cve-",
            "malicious",
            "reorg",
            "51%",
        ]
    ):
        return "security"

    if any(
        w in t
        for w in [
            "long ",
            "short ",
            "liquidat",
            "leverage",
            "perp",
            "futures",
            "pnl",
            "position",
            "invalidation",
            "htf",
            "ltf",
            "timeframe",
            "chart",
            "candle",
            "resistance",
            "support",
            "breakout",
            "margin",
            "rsi",
            "macd",
            "stop loss",
            "take profit",
            "entry",
            "exit",
            "bearish",
            "bullish",
            "dump",
            "pump",
        ]
    ):
        return "trading"

    if any(
        w in t
        for w in [
            "fed ",
            "interest rate",
            "inflation",
            "cpi",
            "pce",
            "gdp",
            "recession",
            "treasury",
            "central bank",
            "monetary",
            "fiscal",
            "economy",
            "tariff",
            "dollar",
            "bond",
        ]
    ):
        return "macro"

    if any(
        w in t
        for w in [
            "gpt",
            "chatgpt",
            "llm",
            "claude",
            "openai",
            "machine learning",
            "neural",
            "ai tool",
            "artificial intelligence",
            "gemini",
            "diffusion",
            "transformer",
            "prompt",
            "copilot",
        ]
    ):
        return "ai-ml"

    if any(
        w in t
        for w in [
            "solidity",
            "smart contract",
            "deploy",
            "github",
            "typescript",
            "python",
            "rust ",
            "evm",
            "bytecode",
            "compiler",
            "git ",
            "npm",
            "docker",
            "api ",
            "sdk",
            "framework",
            "library",
            "open source",
            "repo",
            "css",
            "html",
            "javascript",
            "react",
            "vue",
            "next.js",
        ]
    ):
        return "coding"

    if any(
        w in t
        for w in [
            "tool",
            "app ",
            "software",
            "extension",
            "plugin",
            "self-host",
            "automation",
            "workflow",
            "notion",
            "obsidian",
            "figma",
            "chrome",
            "website",
        ]
    ):
        return "tools"

    if any(
        w in t
        for w in [
            "defi",
            "yield",
            "apy",
            "apr",
            "liquidity",
            "pool",
            "swap",
            "amm",
            "lending",
            "borrow",
            "vault",
            "staking",
            "tvl",
            "protocol",
            "uniswap",
            "aave",
            "compound",
            "curve",
            "yearn",
            "anchor",
            "terra",
            "sushi",
            "balancer",
        ]
    ):
        return "crypto-defi"

    if any(
        w in t
        for w in [
            "bitcoin",
            "btc",
            "eth",
            "ethereum",
            "crypto",
            "token",
            "blockchain",
            "web3",
            "nft",
            "dao",
            "wallet",
            "chain",
            "layer 2",
            "l2",
            "zk",
            "rollup",
            "mainnet",
            "testnet",
            "mint",
            "gas fee",
            "metamask",
            "dapp",
        ]
    ):
        return "crypto-defi"

    if any(
        w in t
        for w in [
            "$",
            "price",
            "market",
            "buy ",
            "sell ",
            "hold ",
            "rally",
            "crash",
            "moon",
            "rekt",
            "ath",
            "atl",
        ]
    ):
        return "market-commentary"

    if any(w in t for w in ["book", "reading", "read ", "author", "novel", "wrote"]):
        return "books"

    if any(
        w in t
        for w in [
            "productivity",
            "routine",
            "habit",
            "focus",
            "discipline",
            "morning",
            "schedule",
            "time management",
            "efficiency",
        ]
    ):
        return "productivity"

    if any(
        w in t
        for w in [
            "career",
            "job",
            "hire",
            "interview",
            "resume",
            "learn",
            "course",
            "tutorial",
            "education",
            "skill",
        ]
    ):
        return "career"

    if any(
        w in t
        for w in [
            "health",
            "fitness",
            "workout",
            "gym",
            "diet",
            "sleep",
            "mental",
            "meditation",
            "therapy",
            "relationship",
            "dating",
            "parenting",
            "travel",
        ]
    ):
        return "lifestyle"

    if any(
        w in t
        for w in [
            "wisdom",
            "philosophy",
            "mindset",
            "stoic",
            "lesson",
            "truth",
            "meaning",
            "advice",
        ]
    ):
        return "philosophy"

    if any(
        w in t
        for w in [
            "startup",
            "founder",
            "revenue",
            "business",
            "company",
            "investor",
            "funding",
            "raise",
            "valuation",
            "growth",
            "saas",
            "enterprise",
        ]
    ):
        return "business"

    if any(
        w in t
        for w in [
            "design",
            "ui",
            "ux",
            "figma",
            "aesthetic",
            "visual",
            "typography",
            "color",
            "brand",
            "logo",
        ]
    ):
        return "design"

    if any(
        w in t
        for w in [
            "lmao",
            "lol",
            "🤣",
            "😂",
            "funny",
            "joke",
            "meme",
            "wild",
            "bruh",
            "lfg",
            "gm ",
            "gn ",
            "vibes",
        ]
    ):
        return "social"

    if any(w in t for w in ["thread", "🧵", "1/", "/n"]):
        return "thread"

    if any(
        w in t
        for w in [
            "recommend",
            "favorite",
            "best ",
            "top ",
            "list of",
            "check out",
            "must ",
            "cheat sheet",
            "guide",
        ]
    ):
        return "recommendations"

    return "other"


def extract_tweets_from_chroma(db_path: Path) -> list[dict]:
    client = chromadb.PersistentClient(path=str(db_path))
    ef = embedding_functions.DefaultEmbeddingFunction()
    coll = client.get_collection("likes", embedding_function=ef)

    results = coll.get(include=["documents", "metadatas"])

    tweets = []
    for i, doc in enumerate(results["documents"]):
        tweets.append(
            {
                "id": results["ids"][i],
                "text": doc,
                "url": results["metadatas"][i].get("url", ""),
                "source": results["metadatas"][i].get("source_file", ""),
            }
        )
    return tweets


def export_to_csv(tweets: list[dict], output_path: Path):
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["tweet_id", "category", "text", "url", "source"])
        for t in tweets:
            text = t["text"].replace("\n", " ")[:1000]
            writer.writerow([t["id"], t["category"], text, t["url"], t["source"]])


def export_to_excel(tweets: list[dict], output_path: Path):
    try:
        from openpyxl import Workbook
    except ImportError:
        print("openpyxl not installed. Run: uv add openpyxl")
        return

    wb = Workbook()
    ws = wb.active
    ws.title = "All Tweets"

    headers = ["tweet_id", "category", "text", "url", "source"]
    for col, header in enumerate(headers, 1):
        ws.cell(row=1, column=col, value=header)

    for row, t in enumerate(tweets, 2):
        ws.cell(row=row, column=1, value=t["id"])
        ws.cell(row=row, column=2, value=t["category"])
        ws.cell(row=row, column=3, value=t["text"][:1000])
        ws.cell(row=row, column=4, value=t["url"])
        ws.cell(row=row, column=5, value=t["source"])

    ws.column_dimensions["A"].width = 20
    ws.column_dimensions["B"].width = 18
    ws.column_dimensions["C"].width = 80
    ws.column_dimensions["D"].width = 45
    ws.column_dimensions["E"].width = 12

    ws.freeze_panes = "A2"
    ws.auto_filter.ref = f"A1:E{len(tweets) + 1}"

    wb.save(output_path)


def run_categorization():
    project_root = Path(__file__).parent.parent
    db_path = project_root / "data" / "chroma"
    data_dir = project_root / "data"

    if not db_path.exists():
        print(
            "Error: No ChromaDB found. Run ingestion first: uv run python -m src.ingest"
        )
        return

    print("Extracting tweets from ChromaDB...")
    tweets = extract_tweets_from_chroma(db_path)
    print(f"Found {len(tweets)} tweets")

    print("Categorizing...")
    for t in tweets:
        t["category"] = categorize(t["text"])

    from collections import Counter

    cats = Counter(t["category"] for t in tweets)
    print("\nCategory distribution:")
    for cat, count in cats.most_common():
        pct = count / len(tweets) * 100
        print(f"  {cat}: {count} ({pct:.1f}%)")

    data_dir.mkdir(exist_ok=True)

    json_path = data_dir / "tweets_categorized.json"
    with open(json_path, "w") as f:
        json.dump(tweets, f)
    print(f"\n✓ Saved JSON: {json_path}")

    csv_path = data_dir / "tweets_categorized.csv"
    export_to_csv(tweets, csv_path)
    print(f"✓ Saved CSV: {csv_path}")

    xlsx_path = data_dir / "tweets_categorized.xlsx"
    export_to_excel(tweets, xlsx_path)
    print(f"✓ Saved Excel: {xlsx_path}")


if __name__ == "__main__":
    run_categorization()
