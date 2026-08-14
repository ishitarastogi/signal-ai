"""Daily digest pipeline orchestration."""


from signal_ai.database.repositories import save_content_item
from signal_ai.ingestion.cleaning import clean_content_item
from signal_ai.ingestion.dedupe import deduplicate_items
from signal_ai.ingestion.rss import fetch_rss_feed, load_sources
from signal_ai.processing.service import process_recent_items


def run_ingestion():
    sources = load_sources()

    all_items = []

    for source in sources:
        print(f"Fetching: {source['name']}")

        items = fetch_rss_feed(
            url=source["url"],
            source=source["name"],
        )

        cleaned_items = [
            clean_content_item(item)
            for item in items
        ]

        all_items.extend(cleaned_items)

    unique_items = deduplicate_items(all_items)

    print(f"Fetched: {len(all_items)} items")
    print(f"Unique: {len(unique_items)} items")

    for item in unique_items:
        save_content_item(item)

    print("Ingestion complete.")


def run_llm_processing(hours: int = 24, limit: int | None = None):
    result = process_recent_items(hours=hours, limit=limit)

    print(f"Recent unprocessed items: {result.total_items}")
    print(f"Processed: {result.processed_count}")
    print(f"Failed: {result.failed_count}")

    for error in result.errors:
        print(error)

    return result


if __name__ == "__main__":
    run_ingestion()
