# X Likes Aggregator

X Likes Aggregator is a powerful tool designed to help you organize, categorize, and explore your Twitter/X likes export. By leveraging semantic search and keyword-based categorization, it transforms a flat list of likes into a searchable, organized knowledge base.

## Features

- **Semantic Search**: Find tweets based on meaning and context, not just exact keywords. Uses ChromaDB with local MiniLM embeddings for private, fast search.
- **Keyword Categorization**: Automatically groups tweets into categories such as `crypto-defi`, `trading`, `coding`, `ai-ml`, `security`, `books`, `tools`, and more.
- **Excel/CSV Export**: Export your categorized likes to `.xlsx` or `.csv` for easy viewing and filtering in spreadsheet applications.
- **Multi-Account Support**: Seamlessly parses and deduplicates multiple `like.js` files (e.g., `like.js`, `like 2.js`).
- **Rich CLI**: Clean command-line interface with formatted output.

## How to Get Your X Data

1. Log in to your Twitter/X account.
2. Go to **Settings and privacy** > **Your account** > **Download an archive of your data**.
3. Request your archive. It may take 24 hours or more for X to prepare it.
4. Once you receive the email notification, download the ZIP file and extract it.
5. Navigate to the extracted folder, then to the `data` subfolder.
6. Locate your `like.js` file (and any others like `like 2.js`).

## Installation

This project uses `uv` for fast Python package management.

```bash
# Clone the repository and sync dependencies
uv sync
```

## How to Use

1. **Prepare Data**: Place your `like.js` (and other `like*.js` files) into the project root directory.
2. **Ingest Likes**: Parse the data and build the semantic search index.
   ```bash
   uv run python -m src.ingest
   ```
   *Alternative:* `uv run xquery ingest`
3. **Categorize**: Run the categorization tool to tag tweets and export them.
   ```bash
   uv run python -m src.categorize
   ```
4. **Search**: Query your likes using semantic search.
   ```bash
   uv run python -m src.query "artificial intelligence tools"
   ```
   *Alternative:* `uv run xquery search "artificial intelligence tools"`

## Commands Reference

| Command | Description |
|---------|-------------|
| `uv run python -m src.ingest` | Ingests all `like*.js` files into the local ChromaDB. |
| `uv run python -m src.query "<query>"` | Performs a semantic search over your likes. |
| `uv run python -m src.categorize` | Categorizes tweets based on keywords and exports to Excel/CSV. |
| `uv run xquery ingest` | CLI shortcut for the ingestion process. |
| `uv run xquery search <query>` | CLI shortcut for semantic search. |

## Data Storage

- `data/chroma`: The local vector database containing embeddings.
- `data/tweets_categorized.xlsx`: The final categorized export.
- `data/all_tweets.json`: A consolidated JSON of all unique tweets found.
