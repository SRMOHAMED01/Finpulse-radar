import json
import os
from pathlib import Path

from scrapy.exceptions import DropItem


class FinpulsePipeline:
    def open_spider(self, spider):
        self.seen = set()
        self.out_dir = os.getenv("DATA_ROOT", "../../data")
        self.out_dir = os.path.join(self.out_dir, "raw", "news")
        os.makedirs(self.out_dir, exist_ok=True)

    def process_item(self, item, spider):
        required = ("event_id", "source", "url", "title", "published_at", "collected_at", "content_hash")
        if any(not item.get(field) for field in required):
            raise DropItem("missing required fields")
        event_id = item["event_id"]
        if event_id in self.seen:
            raise DropItem("duplicate event_id")
        self.seen.add(event_id)
        date = (item.get("collected_at") or "")[:10] or "unknown"
        folder = Path(self.out_dir) / date
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{event_id}.json"
        temporary_path = path.with_suffix(".json.tmp")
        temporary_path.write_text(json.dumps(dict(item), ensure_ascii=False, indent=2, default=str), encoding="utf-8")
        os.replace(temporary_path, path)
        return item

    def close_spider(self, spider):
        pass
