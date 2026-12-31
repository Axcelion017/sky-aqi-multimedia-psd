"""Group-aware stratified dataset splitter (Tahap 2 Wajib — SEBELUM augmentasi)."""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from collections.abc import Sequence
from typing import Any

from sky_aqi.config import SplitConfig
from sky_aqi.guardrails import assert_no_split_leakage


class StratifiedAntiLeakageSplitter:
    """Membagi manifest menjadi train/val/test secara deterministik berbasis sesi tanpa kebocoran hari."""

    def __init__(self, split_cfg: SplitConfig, seed: int) -> None:
        self._cfg = split_cfg
        self._seed = seed

    def assign_splits(self, rows: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
        """Tambahkan kolom ``split`` secara berstrata per sesi (kota+tanggal utuh, 0 kebocoran hari)."""
        rng = random.Random(self._seed)

        # Jaga agar 1 grup (kota + tanggal) selalu masuk split yang sama (tidak terpecah lintas kelas)
        groups_all: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in rows:
            grp_val = str(row.get(self._cfg.group_column) or row["image_id"])
            groups_all[grp_val].append(dict(row))

        by_class: dict[str, dict[str, list[dict[str, Any]]]] = defaultdict(dict)
        for grp_val, items in groups_all.items():
            dominant_cls = Counter(str(item[self._cfg.stratify_column]) for item in items).most_common(1)[0][0]
            by_class[dominant_cls][grp_val] = items

        assigned: list[dict[str, Any]] = []
        for cls_label in sorted(by_class.keys()):
            groups = list(by_class[cls_label].items())
            rng.shuffle(groups)
            groups.sort(key=lambda kv: len(kv[1]), reverse=True)

            # Hitung kuota berdasarkan jumlah SESI unik (bukan jumlah frame video) agar 1 video panjang
            # tidak menghabiskan jatah split test.
            total_sessions = sum(self._session_count(items) for _, items in groups)
            targets = {
                "train": max(total_sessions * self._cfg.train_ratio, 1.0),
                "val": max(total_sessions * self._cfg.val_ratio, 1.0),
                "test": max(total_sessions * self._cfg.test_ratio, 1.0),
            }
            counts = {"train": 0, "val": 0, "test": 0}

            for _, group_rows in groups:
                # Pilih split dengan defisit rasio terbesar; jika seri, dahulukan train agar sesi terbesar tidak langsung ke test
                split_name = max(
                    ("train", "val", "test"),
                    key=lambda s: (targets[s] - counts[s]) / targets[s],
                )
                counts[split_name] += self._session_count(group_rows)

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

    @staticmethod
    def _session_count(items: Sequence[dict[str, Any]]) -> int:
        """Hitung jumlah sesi unik (waktu pengambilan berbeda) di dalam satu grup."""
        return len({row.get("datetime_iso") or row["image_id"] for row in items})
