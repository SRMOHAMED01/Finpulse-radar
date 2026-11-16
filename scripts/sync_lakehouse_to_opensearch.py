"""Index local Silver news JSONL into OpenSearch."""

from __future__ import annotations

import argparse
import json
import os

from apps.api.opensearch import index_news_documents
from apps.api.repository import read_table


def main() -> None:
    parser = argparse.ArgumentParser(description="Index Silver news into OpenSearch")
    parser.add_argument("--data-root", default=os.getenv("DATA_ROOT", "data"))
    args = parser.parse_args()

    if args.data_root:
        os.environ["LAKEHOUSE_PATH"] = os.path.join(args.data_root, "lakehouse")
    articles = read_table("silver", "news.jsonl")
    count = index_news_documents(articles)
    print(json.dumps({"indexed": count, "source": "silver/news.jsonl"}, indent=2))


if __name__ == "__main__":
    main()
