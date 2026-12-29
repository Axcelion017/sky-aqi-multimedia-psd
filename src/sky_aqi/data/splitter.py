"""Group-aware stratified dataset splitter (Tahap 2 Wajib — SEBELUM augmentasi)."""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Sequence
from typing import Any

from sky_aqi.config import SplitConfig
from sky_aqi.guardrails import assert_no_split_leakage


class StratifiedAntiLeakageSplitter:
    """Membagi manifest menjadi train/val/test secara deterministik tanpa kebocoran grup."""

    def __init__(self, split_cfg: SplitConfig, seed: int) -> None:
        self._cfg = split_cfg
        self._seed = seed

    def assign_splits(self, rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
        """Tambahkan kolom ``split`` ke setiap baris secara berstrata & bebas overlap grup."""
        rng = random.Random(self._seed)

        # Kelompokkan per kelas terlebih dahulu agar distribusi 4 kelas seimbang di tiap split
        by_class: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(lambda: defaultdict(list))
        for row in rows:
            cls_label = str(row[self._cfg.stratify_column])
            grp_val = str(row.get(self._cfg.group_column) or row["image_id"])
            by_class[cls_label][grp_val].append(dict(row))

        assigned: list[dict[str, Any]] = []
        for cls_label in sorted(by_class.keys()):
            groups = list(by_class[cls_label].items())
            rng.shuffle(groups)
            # Urutkan dari grup terbesar ke terkecil (bin-packing) agar pembagian akurat
            groups.sort(key=lambda kv: len(kv[1]), reverse=True)

            total_items = sum(len(items) for _, items in groups)
            targets = {
                "train": max(total_items * self._cfg.train_ratio, 1.0),
                "val": max(total_items * self._cfg.val_ratio, 1.0),
                "test": max(total_items * self._cfg.test_ratio, 1.0),
            }
            counts = {"train": 0, "val": 0, "test": 0}

            for _, group_rows in groups:
                # Pilih split dengan defisit rasio terbesar (prioritaskan test/val jika seri)
                split_name = max(
                    ("test", "val", "train"),
                    key=lambda s: (targets[s] - counts[s]) / targets[s],
                )
                counts[split_name] += len(group_rows)

                for item in group_rows:
                    item["split"] = split_name
                    assigned.append(item)

        # Verifikasi keras menggunakan guardrail anti-leakage
        assert_no_split_leakage(
            assigned,
            id_key="image_id",
            split_key="split",
            group_key=self._cfg.group_column,
        )
        return assigned
