from pathlib import Path

from data_pulse.domain.models import CollectionBatch


class LocalJsonStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir

    def save_batch(self, batch: CollectionBatch) -> Path:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        date = batch.collected_at.strftime("%Y%m%d_%H%M%S_%f")
        path = self.data_dir / f"ecosense_{date}.json"
        path.write_text(batch.model_dump_json(indent=2), encoding="utf-8")
        return path
