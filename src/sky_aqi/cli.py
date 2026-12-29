"""Entry point CLI terpadu untuk seluruh alur Kommul & Titik Serah PSD."""

from __future__ import annotations

import argparse
from pathlib import Path

from sky_aqi.config import ProjectConfig


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m sky_aqi.cli",
        description="CLI Final Project Terintegrasi Kommul (21307) & PSD (52337) — Sky AQI",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    def _add_cfg(p: argparse.ArgumentParser) -> None:
        p.add_argument("--config", default="config.yaml", help="Path ke config.yaml")

    p_check = sub.add_parser("check-config", help="Validasi config.yaml dan struktur folder")
    _add_cfg(p_check)

    p_cur = sub.add_parser("curate", help="Kurasi 600 citra Kaggle (4 kelas x 150) + split anti-leak")
    _add_cfg(p_cur)
    p_cur.add_argument("--source-dir", required=True, help="Folder Country_wise_Dataset dari Kaggle")
    p_cur.add_argument("--metadata-csv", default=None, help="Path opsional ke CSV sensor Kaggle")

    p_aud = sub.add_parser("audit", help="Bagian A: Audit Pillow & hitungan raw/bpp/300 DPI (Razqa)")
    _add_cfg(p_aud)

    p_fmt = sub.add_parser("bench-formats", help="Bagian A.4: Benchmark PNG vs JPEG vs WebP (Pradana)")
    _add_cfg(p_fmt)

    p_pipe = sub.add_parser("run-pipeline", help="Bagian B: Jalankan Pipeline Citra 5 Tahap Wajib (Michael)")
    _add_cfg(p_pipe)

    p_exp = sub.add_parser("run-experiments", help="Bagian C: Eksperimen 3x3 OFAT & crop artefak (Arif)")
    _add_cfg(p_exp)

    p_feat = sub.add_parser("extract-features", help="Titik Serah M2: Bangun sky_aqi_features.csv (Michael)")
    _add_cfg(p_feat)
    p_feat.add_argument(
        "--offline", action="store_true", help="Lewati panggilan Open-Meteo API (isi cuaca None)"
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    cfg = ProjectConfig.from_yaml(args.config)

    if args.command == "check-config":
        print(f"[OK] Config valid: {cfg.name} (seed={cfg.random_seed})")
        print(f"     Raw dir   : {cfg.paths.raw_dir}")
        print(f"     Manifest  : {cfg.paths.manifest_csv}")
        print(f"     Split     : {cfg.split.train_ratio}/{cfg.split.val_ratio}/{cfg.split.test_ratio}")
        print(f"     OFAT 3x3  : px={cfg.experiments.resolutions_px}, Q={cfg.experiments.jpeg_qualities}, bit={cfg.experiments.bit_depths}")
        return 0

    if args.command == "curate":
        from sky_aqi.data.curator import KaggleAQICurator

        meta_csv = Path(args.metadata_csv) if args.metadata_csv else None
        out = KaggleAQICurator(cfg).curate(Path(args.source_dir), metadata_csv=meta_csv)
        print(f"[OK] Kurasi 600 citra selesai. Manifest: {out}")
        return 0

    if args.command == "audit":
        from sky_aqi.multimedia.audit import PillowMetadataAuditor

        out = PillowMetadataAuditor(cfg).run()
        print(f"[OK] Audit metadata Pillow selesai: {out}")
        return 0

    if args.command == "bench-formats":
        from sky_aqi.multimedia.format_bench import ImageFormatBenchmarker

        out = ImageFormatBenchmarker(cfg).run()
        print(f"[OK] Benchmark PNG/JPEG/WebP selesai: {out}")
        return 0

    if args.command == "run-pipeline":
        from sky_aqi.multimedia.pipeline import MultimediaPipelineRunner

        log_path = MultimediaPipelineRunner(cfg).run()
        print(f"[OK] Pipeline 5 tahap selesai. Log benchmark: {log_path}")
        return 0

    if args.command == "run-experiments":
        from sky_aqi.multimedia.experiments import OFATExperimentRunner

        out_csv = OFATExperimentRunner(cfg).run()
        print(f"[OK] Eksperimen 3x3 OFAT & panel artefak selesai: {out_csv}")
        return 0

    if args.command == "extract-features":
        from sky_aqi.features.builder import FeatureTableBuilder
        from sky_aqi.features.weather import NullWeatherProvider

        provider = NullWeatherProvider() if args.offline else None
        base_csv, comp_csv = FeatureTableBuilder(cfg, weather_provider=provider).build_all()
        print(f"[OK] Titik Serah M2 selesai:\n  - Baseline : {base_csv}\n  - Kompresi : {comp_csv}")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
