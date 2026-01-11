"""CLI for x-bookmarks-aggregator."""

from pathlib import Path

import click
from rich.console import Console
from rich.markdown import Markdown

from .ingest import ingest_likes
from .query import format_results, search_likes

console = Console()


@click.group()
def main():
    """Query your Twitter/X likes with semantic search."""
    pass


@main.command()
@click.option("--data-dir", type=click.Path(exists=True, path_type=Path), default=".")
def ingest(data_dir: Path):
    """Ingest likes.js files into the database."""
    db_path = data_dir / "data" / "chroma"
    db_path.mkdir(parents=True, exist_ok=True)
    count = ingest_likes(data_dir, db_path)
    console.print(f"[green]✓ Ingested {count} likes[/green]")


@main.command()
@click.argument("query", nargs=-1, required=True)
@click.option("-n", "--num-results", default=10, help="Number of results to return")
def search(query: tuple[str, ...], num_results: int):
    """Search your likes."""
    query_str = " ".join(query)
    db_path = Path.cwd() / "data" / "chroma"

    if not db_path.exists():
        console.print("[red]Database not found. Run 'xquery ingest' first.[/red]")
        return

    results = search_likes(query_str, n_results=num_results, db_path=db_path)
    output = format_results(results)
    console.print(Markdown(output))


if __name__ == "__main__":
    main()
