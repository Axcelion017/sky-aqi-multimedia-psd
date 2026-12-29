"""Ekstraktor 7 fitur optik kabut polusi dari citra langit (SRP & OCP — PIC: Michael)."""

from __future__ import annotations

from typing import Any


def compute_dark_channel_map(image_rgb: Any, patch_size: int = 15) -> Any:
    """Hitung peta Dark Channel Prior (He et al., 2011) pada rentang [0, 1]."""
    import cv2
    import numpy as np

    norm = image_rgb.astype(np.float32) / 255.0
    min_rgb = np.min(norm, axis=2)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (patch_size, patch_size))
    return cv2.erode(min_rgb, kernel)


class SkyOpticalFeatureExtractor:
    """Mengekstrak 7 fitur optik kabut + fitur konstruksi ``haze_contrast_ratio``."""

    def __init__(self, patch_size: int = 15, fft_radius_ratio: float = 0.25) -> None:
        self._patch_size = patch_size
        self._fft_radius_ratio = fft_radius_ratio

    def extract(self, image_rgb: Any) -> dict[str, float]:
        """Ekstrak seluruh fitur optik dari array RGB uint8 (H, W, 3)."""
        import cv2
        import numpy as np

        dark_map = compute_dark_channel_map(image_rgb, patch_size=self._patch_size)
        dark_mean = float(np.mean(dark_map))
        dark_p90 = float(np.percentile(dark_map, 90))

        gray = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2GRAY)
        lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())

        hsv = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2HSV).astype(np.float32)
        hsv_sat_mean = float(np.mean(hsv[:, :, 1]) / 255.0)
        hsv_val_mean = float(np.mean(hsv[:, :, 2]) / 255.0)

        lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
        lab_l_std = float(np.std(lab[:, :, 0]))

        # Energi spektrum frekuensi tinggi 2D FFT (kabut meredam frekuensi tinggi/tepi)
        f_shift = np.fft.fftshift(np.fft.fft2(gray.astype(np.float32)))
        mag = np.abs(f_shift) ** 2
        h, w = gray.shape
        yy, xx = np.ogrid[:h, :w]
        cy, cx = h / 2.0, w / 2.0
        radius = min(h, w) * self._fft_radius_ratio
        high_mask = ((yy - cy) ** 2 + (xx - cx) ** 2) >= (radius ** 2)
        total_energy = float(np.sum(mag)) + 1e-12
        fft_high_ratio = float(np.sum(mag[high_mask]) / total_energy)

        haze_contrast_ratio = float(dark_mean / (lab_l_std + 1e-6))

        return {
            "dark_channel_mean": round(dark_mean, 6),
            "dark_channel_p90": round(dark_p90, 6),
            "laplacian_var": round(lap_var, 4),
            "hsv_sat_mean": round(hsv_sat_mean, 6),
            "hsv_val_mean": round(hsv_val_mean, 6),
            "lab_l_std": round(lab_l_std, 4),
            "fft_high_freq_energy": round(fft_high_ratio, 6),
            "haze_contrast_ratio": round(haze_contrast_ratio, 6),
        }
