import json
import os
from scrapy.exceptions import DropItem


class FinpulsePipeline:
    def open_spider(self, spider):
        self.seen = set()
        self.out_dir = os.path.join("data", "raw", "news")
        os.makedirs(self.out_dir, exist_ok=True)

    def process_item(self, item, spider):
        if not item.get("title") or not item.get("url") or not item.get("published_at"):
            raise DropItem("missing required fields")
        if item.get("event_id") in self.seen:
            raise DropItem("duplicate event_id")
        self.seen.add(item.get("event_id"))
        date = (item.get("collected_at") or "")[:10] or "unknown"
        folder = os.path.join(self.out_dir, date)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, f"{item.get('event_id')}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dict(item), f, ensure_ascii=False, indent=2, default=str)
        return item

    def close_spider(self, spider):
        pass
