"""Penyedia data cuaca historis Open-Meteo API dengan local JSON cache (DIP)."""

from __future__ import annotations

import json
from pathlib import Path

from sky_aqi.config import OpenMeteoConfig


class NullWeatherProvider:
    """Implementasi offline/mock untuk pengujian tanpa akses jaringan (DIP)."""

    def get_hourly_weather(self, city: str, datetime_iso: str) -> dict[str, float | None]:
        return {
            "cloud_cover": None,
            "relative_humidity_2m": None,
            "precipitation": None,
            "temperature_2m": None,
        }


class OpenMeteoWeatherProvider:
    """Mengambil data cuaca historis gratis Open-Meteo berdasarkan kota & tanggal ISO."""

    def __init__(self, cfg: OpenMeteoConfig, cache_path: Path) -> None:
        self._cfg = cfg
        self._cache_path = cache_path
        self._cache: dict[str, dict[str, float | None]] = self._load_cache()

    def get_hourly_weather(self, city: str, datetime_iso: str) -> dict[str, float | None]:
        empty: dict[str, float | None] = {v: None for v in self._cfg.hourly_variables}
        if not self._cfg.enabled or not datetime_iso or city not in self._cfg.city_coordinates:
            return empty

        date_str = datetime_iso[:10]
        hour_key = datetime_iso[:13].replace(" ", "T")  # YYYY-MM-DDTHH
        day_key = f"{city}|{date_str}"

        if day_key not in self._cache:
            lat, lon = self._cfg.city_coordinates[city]
            try:
                import requests

                resp = requests.get(
                    self._cfg.base_url,
                    params={
                        "latitude": lat,
                        "longitude": lon,
                        "start_date": date_str,
                        "end_date": date_str,
                        "hourly": ",".join(self._cfg.hourly_variables),
                        "timezone": "auto",
                    },
                    timeout=self._cfg.timeout_seconds,
                )
                resp.raise_for_status()
                payload = resp.json().get("hourly", {})
                times: list[str] = payload.get("time", [])
                hourly_map: dict[str, dict[str, float | None]] = {}
                for idx, t_str in enumerate(times):
                    hourly_map[t_str[:13]] = {
                        var: (
                            float(payload[var][idx])
                            if var in payload and idx < len(payload[var]) and payload[var][idx] is not None
                            else None
                        )
                        for var in self._cfg.hourly_variables
                    }
                self._cache[day_key] = hourly_map
                self._save_cache()
            except Exception as exc:
                # Jangan simpan kegagalan ke cache agar dapat dicoba ulang pada run berikutnya
                print(f"[PERINGATAN] Cuaca {day_key} gagal diambil dari Open-Meteo: {exc}")
                return empty

        day_map = self._cache.get(day_key, {})
        if isinstance(day_map, dict) and hour_key in day_map:
            return day_map[hour_key]
        if isinstance(day_map, dict) and day_map:
            # Fallback ke jam tengah hari (12:00) atau entri pertama hari tersebut
            noon_key = f"{date_str}T12"
            return day_map.get(noon_key, next(iter(day_map.values())))
        return empty

    def _load_cache(self) -> dict[str, dict[str, float | None]]:
        if self._cache_path.exists():
            try:
                return json.loads(self._cache_path.read_text(encoding="utf-8"))
            except Exception:
                return {}
        return {}

    def _save_cache(self) -> None:
        self._cache_path.parent.mkdir(parents=True, exist_ok=True)
        self._cache_path.write_text(json.dumps(self._cache, indent=2), encoding="utf-8")
