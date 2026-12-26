"""Order-Tracking Vibration Digital Signal Processing (DSP) Module (B2.4, HMS-09, PS-26054).

Extracts shaft-synchronous order harmonics (1X, 2X, 3X, subharmonic whirl, gear mesh, and bearing defect orders)
from high-rate vibration waveforms (e.g. 51.2 kHz accelerometer signal or structural acoustics dynamics)
and downsamples order spectrum amplitudes to 20 Hz for the canonical telemetry Frame.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional
import numpy as np

from backend.physics.engine_config import EngineConfig, load_engine_config
from backend.physics.structure import BearingGeometry


@dataclass
class OrderSpectrumReport:
    """Spectral analysis report for instantaneous vibration orders."""
    rpm: float
    f0_hz: float
    order_1x_rms_g: float
    order_2x_rms_g: float
    order_3x_prop_rms_g: float
    subharmonic_whirl_g: float
    gear_mesh_rms_g: float
    bearing_bpfo_g: float
    total_rms_g: float
    orders_dict: Dict[str, float] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, float]:
        return {
            "1X": round(self.order_1x_rms_g, 4),
            "2X": round(self.order_2x_rms_g, 4),
            "3X_prop": round(self.order_3x_prop_rms_g, 4),
            "sub_whirl": round(self.subharmonic_whirl_g, 4),
            "gear_mesh": round(self.gear_mesh_rms_g, 4),
            "bpfo": round(self.bearing_bpfo_g, 4),
            "total_rms": round(self.total_rms_g, 4),
        }


class OrderTracker:
    """
    Computes order-tracked spectral components from vibration waveforms.
    
    Bridges the 51.2 kHz acoustic/structural domain with the 20 Hz Frame telemetry contract.
    """

    def __init__(self, engine_config_or_id: EngineConfig | str = "rotax_912is") -> None:
        if isinstance(engine_config_or_id, str):
            self.cfg = load_engine_config(engine_config_or_id)
        else:
            self.cfg = engine_config_or_id
        self.reduction_ratio = 2.43
        self.bearing_geom = BearingGeometry()

    def extract_orders_from_waveform(
        self,
        raw_accel: np.ndarray,
        rpm: float,
        fs_hz: float = 51200.0,
    ) -> OrderSpectrumReport:
        """Extract order amplitudes from a high-rate acceleration time series using Hann-windowed FFT."""
        n = len(raw_accel)
        if n < 32 or rpm < 50.0:
            return OrderSpectrumReport(
                rpm=rpm, f0_hz=rpm / 60.0,
                order_1x_rms_g=0.0, order_2x_rms_g=0.0, order_3x_prop_rms_g=0.0,
                subharmonic_whirl_g=0.0, gear_mesh_rms_g=0.0, bearing_bpfo_g=0.0,
                total_rms_g=0.0, orders_dict={}
            )

        f0 = rpm / 60.0
        prop_f0 = f0 / self.reduction_ratio

        # Windowing
        window = np.hanning(n)
        scale = 1.0 / np.sum(window)
        fft_vals = np.fft.rfft(raw_accel * window)
        fft_mag = np.abs(fft_vals) * 2.0 * scale
        freqs = np.fft.rfftfreq(n, d=1.0 / fs_hz)

        def peak_near(target_hz: float, bandwidth_ratio: float = 0.12) -> float:
            if target_hz <= 0 or target_hz >= fs_hz / 2.0:
                return 0.0
            bw = max(1.5, target_hz * bandwidth_ratio)
            mask = (freqs >= target_hz - bw) & (freqs <= target_hz + bw)
            if not np.any(mask):
                return 0.0
            # Root sum of squares in bin vicinity
            return float(np.sqrt(np.sum(fft_mag[mask] ** 2)))

        a_1x = peak_near(f0)
        a_2x = peak_near(2.0 * f0)
        a_3x_prop = peak_near(3.0 * prop_f0)
        a_sub = peak_near(0.45 * f0)
        gear_mesh_freq = self.reduction_ratio * f0 * 18.0 / 2.43  # Gear mesh harmonic
        a_mesh = peak_near(gear_mesh_freq)
        bpfo_freq = self.bearing_geom.bpfo_order * f0
        a_bpfo = peak_near(bpfo_freq)

        total_rms = float(np.sqrt(np.mean(raw_accel ** 2)))

        report = OrderSpectrumReport(
            rpm=rpm,
            f0_hz=f0,
            order_1x_rms_g=a_1x,
            order_2x_rms_g=a_2x,
            order_3x_prop_rms_g=a_3x_prop,
            subharmonic_whirl_g=a_sub,
            gear_mesh_rms_g=a_mesh,
            bearing_bpfo_g=a_bpfo,
            total_rms_g=total_rms,
        )
        report.orders_dict = report.to_dict()
        return report

    def track(self, raw_accel: Optional[np.ndarray], rpm: float, fs_hz: float) -> Dict[str, float]:
        """Order amplitudes of a RECORDED accelerometer waveform. No waveform means no orders: they are never made up
        from the engine speed (until Dec 2026 they were, and the runtime published them as readings)."""
        if raw_accel is None or len(raw_accel) == 0:
            return {}
        return self.extract_orders_from_waveform(raw_accel, rpm=rpm, fs_hz=fs_hz).orders_dict
