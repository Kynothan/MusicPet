"""Real-time Windows audio capture supporting:
1. Global Mode: 1 shared WASAPI Loopback / Input device split across pets by frequency
2. Source-per-Pet Mode: independent WASAPI Process Loopback (per-window PCM + full FFT)
   or independent WASAPI audio device / Demo per pet!
"""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple

import numpy as np

from .i18n import t
from .logging_setup import get_logger
from .process_loopback import ProcessLoopbackCapture, WindowAudioTarget, list_audio_windows
from .settings import PetConfig

logger = get_logger("audio")

try:
    import pyaudiowpatch as pyaudio
except ImportError:
    pyaudio = None

try:
    import psutil
except ImportError:
    psutil = None


def _is_pid_running(pid: int) -> bool:
    if pid <= 0:
        return False
    if psutil is not None:
        try:
            return psutil.pid_exists(pid)
        except Exception:
            return True
    return True


@dataclass
class AudioDevice:
    index: int
    name: str
    channels: int
    sample_rate: int
    is_loopback: bool
    is_default: bool = False

    @property
    def display_name(self) -> str:
        prefix = t("prefix_audio_pc") if self.is_loopback else t("prefix_input")
        clean = self.name.replace(" [Loopback]", "").strip()
        return f"{prefix} {clean}"


@dataclass
class PetAudioSignal:
    """Per-pet real-time processed audio signal using that pet's exact DSP settings."""

    raw_level: float = 0.0
    energy: float = 0.0
    peak_hit: bool = False
    peak_strength: float = 0.0
    active: bool = False
    # True when THIS pet's own audio source is producing sound (whole band, before freq gating).
    # Lets a pet on a silent source fall asleep while another pet/source keeps playing.
    source_active: bool = False


STAGE_BANDS = 24
EQ_BANDS = 72
SPECTRUM_MIN_HZ = 20.0
SPECTRUM_MAX_HZ = 20000.0


@dataclass
class AudioFrame:
    """Global audio frame summary + classic 24-band stage spectrum + 72-band Settings EQ spectrum."""

    volume: float = 0.0
    bass: float = 0.0
    mid: float = 0.0
    high: float = 0.0
    beat: bool = False
    beat_strength: float = 0.0
    bpm: float = 0.0
    active: bool = False
    spectrum: np.ndarray = field(default_factory=lambda: np.zeros(STAGE_BANDS, dtype=np.float32))
    eq_spectrum: np.ndarray = field(default_factory=lambda: np.zeros(EQ_BANDS, dtype=np.float32))
    pet_signals: List[PetAudioSignal] = field(default_factory=list)


@dataclass
class _SpectrumSnapshot:
    timestamp: float
    freqs: np.ndarray
    mag: np.ndarray
    norm_scale: float
    audible: bool


class _PetBandState:
    """Maintains per-pet envelope follower & peak cooldown state."""

    def __init__(self) -> None:
        self.envelope: float = 0.0
        self.prev_raw: float = 0.0
        self.energy_hist: deque[float] = deque(maxlen=24)
        self.last_peak_time: float = 0.0

    def reset(self) -> None:
        self.envelope = 0.0
        self.prev_raw = 0.0
        self.energy_hist.clear()
        self.last_peak_time = 0.0


class _DeviceStreamCapture:
    """Thread-safe PyAudioWPatch stream capturing into a 2048-sample mono float32 ring buffer."""

    def __init__(self, pa, device: AudioDevice, fft_size: int = 2048) -> None:
        self._pa = pa
        self.device = device
        self.sample_rate = device.sample_rate
        self.channels = max(1, device.channels)
        self.fft_size = fft_size
        self._lock = threading.Lock()
        self._ring = np.zeros(fft_size, dtype=np.float32)
        self._last_packet_time: float = 0.0
        self._stream: Any = None
        self.started = False
        self.error_message = ""

    def start(self) -> bool:
        if self._pa is None:
            self.error_message = t("err_pyaudio_missing")
            return False

        def _callback(in_data, frame_count, time_info, status):
            if in_data:
                samples = np.frombuffer(in_data, dtype=np.float32)
                if self.channels > 1 and len(samples) >= self.channels:
                    samples = samples.reshape(-1, self.channels).mean(axis=1)
                n = len(samples)
                if n > 0:
                    with self._lock:
                        if n >= self.fft_size:
                            self._ring[:] = samples[-self.fft_size :]
                        else:
                            self._ring[:-n] = self._ring[n:]
                            self._ring[-n:] = samples
                        self._last_packet_time = time.perf_counter()
            return (None, pyaudio.paContinue)

        try:
            self._stream = self._pa.open(
                format=pyaudio.paFloat32,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                input_device_index=self.device.index,
                frames_per_buffer=256,
                stream_callback=_callback,
            )
            self._stream.start_stream()
            self.started = True
            return True
        except Exception as exc:
            self.error_message = t("err_open_device", name=self.device.name, error=exc)
            self.started = False
            return False

    def read_ring(self) -> Tuple[np.ndarray, float]:
        with self._lock:
            return self._ring.copy(), self._last_packet_time

    def stop(self) -> None:
        if self._stream is not None:
            try:
                if self._stream.is_active():
                    self._stream.stop_stream()
                self._stream.close()
            except Exception:
                logger.debug("Error stopping PyAudio stream", exc_info=True)
            self._stream = None
        self.started = False


class _StreamAnalyzer:
    """Computes FFT, auto-gain, classic 24-band stage spectrum, silky 72-band EQ spectrum, BPM, and history."""

    FFT_SIZE = 2048
    NUM_BANDS = STAGE_BANDS
    NUM_EQ_BANDS = EQ_BANDS

    def __init__(self, sample_rate: int = 48000) -> None:
        self.sample_rate = sample_rate
        self._window = np.hanning(self.FFT_SIZE).astype(np.float32)
        self._freqs = np.fft.rfftfreq(self.FFT_SIZE, 1.0 / sample_rate).astype(np.float32)
        self._band_bins: List[Tuple[int, int]] = []
        self._eq_bins: List[Tuple[int, int]] = []
        self._eq_centers: np.ndarray = np.zeros(self.NUM_EQ_BANDS, dtype=np.float32)
        self._eq_boosts: np.ndarray = np.ones(self.NUM_EQ_BANDS, dtype=np.float32)
        self._compute_band_bins(sample_rate)

        self.history: deque[_SpectrumSnapshot] = deque(maxlen=360)
        self._auto_peak = 0.08
        self._bpm_prev_bass = 0.0
        self._bpm_hist: deque[float] = deque(maxlen=40)
        self._beat_times: deque[float] = deque(maxlen=16)
        self._last_beat_time: float = 0.0
        self.bpm: float = 0.0

        self.smooth_vol = 0.0
        self.smooth_bass = 0.0
        self.smooth_mid = 0.0
        self.smooth_high = 0.0
        self.smooth_spec = np.zeros(self.NUM_BANDS, dtype=np.float32)
        self.smooth_eq = np.zeros(self.NUM_EQ_BANDS, dtype=np.float32)
        self.last_beat = False
        self.last_beat_strength = 0.0
        self.last_active = False

    def _compute_band_bins(self, sample_rate: int) -> None:
        self.sample_rate = sample_rate
        self._freqs = np.fft.rfftfreq(self.FFT_SIZE, 1.0 / sample_rate).astype(np.float32)
        max_len = len(self._freqs)

        # Classic 24-band stage spectrum (32 Hz .. 14 kHz)
        stage_edges = np.geomspace(32.0, min(14000.0, sample_rate * 0.45), self.NUM_BANDS + 1)
        bins: List[Tuple[int, int]] = []
        for i in range(self.NUM_BANDS):
            lo = int(np.searchsorted(self._freqs, stage_edges[i]))
            hi = int(np.searchsorted(self._freqs, stage_edges[i + 1]))
            hi = max(hi, lo + 1)
            bins.append((lo, min(hi, max_len)))
        self._band_bins = bins

        # High-resolution 72-band Settings EQ spectrum (20 Hz .. 20 kHz)
        eq_edges = np.geomspace(SPECTRUM_MIN_HZ, SPECTRUM_MAX_HZ, self.NUM_EQ_BANDS + 1)
        self._eq_centers = np.sqrt(eq_edges[:-1] * eq_edges[1:]).astype(np.float32)
        self._eq_boosts = (1.9 + np.power(np.linspace(0.0, 1.0, self.NUM_EQ_BANDS), 1.15) * 11.5).astype(np.float32)
        eq_bins: List[Tuple[int, int]] = []
        for i in range(self.NUM_EQ_BANDS):
            lo = int(np.searchsorted(self._freqs, eq_edges[i]))
            hi = int(np.searchsorted(self._freqs, eq_edges[i + 1]))
            eq_bins.append((min(lo, max_len - 1), min(hi, max_len)))
        self._eq_bins = eq_bins

    def reset(self, sample_rate: Optional[int] = None) -> None:
        if sample_rate and sample_rate != self.sample_rate:
            self._compute_band_bins(sample_rate)
        self.history.clear()
        self._auto_peak = 0.08
        self._bpm_hist.clear()
        self._beat_times.clear()
        self.bpm = 0.0
        self.smooth_vol = 0.0
        self.smooth_bass = 0.0
        self.smooth_mid = 0.0
        self.smooth_high = 0.0
        self.smooth_spec.fill(0.0)
        self.smooth_eq.fill(0.0)

    def push_pcm(self, ring: np.ndarray, last_pkt: float, dt: float, now: float, global_sens: float) -> None:
        silent_timeout = (now - last_pkt) > 0.18 if last_pkt > 0 else True
        if silent_timeout:
            self.history.append(_SpectrumSnapshot(now, self._freqs, np.zeros_like(self._freqs), 1.0, False))
            decay = math.exp(-dt * 9.0)
            self.smooth_vol *= decay
            self.smooth_bass *= decay
            self.smooth_mid *= decay
            self.smooth_high *= decay
            self.smooth_spec *= decay
            self.smooth_eq *= math.exp(-dt * 7.5)
            if now - self._last_beat_time > 3.0:
                self.bpm *= math.exp(-dt * 2.5)
                if self.bpm < 20.0:
                    self.bpm = 0.0
            self.last_beat = False
            self.last_beat_strength = 0.0
            self.last_active = self.smooth_vol > 0.04
            return

        ring = ring - float(np.mean(ring))
        rms = float(np.sqrt(np.mean(ring * ring)))
        noise_floor = 0.0020
        audible = rms >= noise_floor
        if not audible:
            rms = 0.0

        if rms > self._auto_peak:
            self._auto_peak = self._auto_peak * 0.55 + rms * 0.45
        else:
            self._auto_peak = max(0.028, self._auto_peak * (1.0 - min(0.30, dt * 0.55)))

        windowed = ring * self._window
        mag = (np.abs(np.fft.rfft(windowed)) / (self.FFT_SIZE * 0.5)).astype(np.float32)
        norm_scale = 1.0 / max(self._auto_peak, 0.025)

        self.history.append(_SpectrumSnapshot(now, self._freqs, mag, norm_scale, audible))
        self._update_summary(mag, norm_scale, rms, audible, dt, now, global_sens)

    def push_demo(
        self, mag: np.ndarray, bpm: float, new_quarter: bool, dt: float, now: float, global_sens: float
    ) -> None:
        self.history.append(_SpectrumSnapshot(now, self._freqs, mag, 1.0, True))
        self.bpm = bpm
        self.last_beat = new_quarter
        self.last_beat_strength = 0.85 if new_quarter else 0.0
        self.last_active = True
        vol_norm = float(np.clip(np.max(mag) * 2.4, 0.0, 1.0))
        self._update_spectrum_and_bands(mag, 1.0, vol_norm, global_sens, dt)

    def _update_summary(
        self,
        mag: np.ndarray,
        norm_scale: float,
        rms: float,
        audible: bool,
        dt: float,
        now: float,
        global_sens: float,
    ) -> None:
        freqs = self._freqs
        bass_mask = (freqs >= 28.0) & (freqs < 165.0)
        b_raw = float(np.sqrt(np.mean(mag[bass_mask] ** 2))) * norm_scale * 2.3 if np.any(bass_mask) else 0.0
        b_clamped = float(np.clip(b_raw, 0.0, 1.0))
        self._bpm_hist.append(b_clamped)
        b_delta = max(0.0, b_clamped - self._bpm_prev_bass)
        self._bpm_prev_bass = b_clamped
        b_mean = float(np.mean(self._bpm_hist)) if self._bpm_hist else 0.0

        beat = False
        beat_str = 0.0
        if audible and b_clamped > max(0.22, b_mean * 1.18) and b_delta > 0.07 and (now - self._last_beat_time) >= 0.24:
            beat = True
            beat_str = float(np.clip(0.35 + 0.65 * b_clamped, 0.35, 1.0))
            self._last_beat_time = now
            self._beat_times.append(now)
            self._update_bpm()

        if now - self._last_beat_time > 3.5:
            self.bpm *= math.exp(-dt * 2.0)
            if self.bpm < 20.0:
                self.bpm = 0.0

        vol_norm = float(np.clip((rms * norm_scale) * global_sens, 0.0, 1.0))
        self._update_spectrum_and_bands(mag, norm_scale, vol_norm, global_sens, dt)
        self.last_beat = beat
        self.last_beat_strength = beat_str
        self.last_active = audible or (self.smooth_vol > 0.045)

    def _update_spectrum_and_bands(
        self,
        mag: np.ndarray,
        norm_scale: float,
        vol_norm: float,
        global_sens: float,
        dt: float = 0.016,
    ) -> None:
        # 1. Classic 24-band Stage spectrum
        spec = np.zeros(self.NUM_BANDS, dtype=np.float32)
        for i, (lo, hi) in enumerate(self._band_bins):
            if hi > lo:
                boost = 2.0 + (i / self.NUM_BANDS) * 9.5
                val = float(np.sqrt(np.mean(mag[lo:hi] ** 2))) * norm_scale * boost * global_sens
                spec[i] = float(np.clip(math.pow(max(0.0, val), 0.8), 0.0, 1.0))

        # 2. Silky 72-band Settings EQ spectrum (20 Hz .. 20 kHz) with spatial smoothing
        eq_spec = np.zeros(self.NUM_EQ_BANDS, dtype=np.float32)
        max_freq = float(self._freqs[-1]) if len(self._freqs) > 0 else 20000.0
        for i, (lo, hi) in enumerate(self._eq_bins):
            c_hz = float(self._eq_centers[i])
            if c_hz > max_freq:
                raw_bin = 0.0
            elif hi - lo >= 2:
                raw_bin = float(np.sqrt(np.mean(mag[lo:hi] ** 2)))
            else:
                raw_bin = float(np.interp(c_hz, self._freqs, mag))
            val = raw_bin * norm_scale * float(self._eq_boosts[i]) * global_sens
            eq_spec[i] = float(np.clip(math.pow(max(0.0, val), 0.78), 0.0, 1.0))

        if self.NUM_EQ_BANDS >= 3:
            padded = np.pad(eq_spec, 1, mode="edge")
            eq_spec = (0.20 * padded[:-2] + 0.60 * padded[1:-1] + 0.20 * padded[2:]).astype(np.float32)
            padded2 = np.pad(eq_spec, 1, mode="edge")
            eq_spec = (0.15 * padded2[:-2] + 0.70 * padded2[1:-1] + 0.15 * padded2[2:]).astype(np.float32)

        freqs = self._freqs
        bass_mask = (freqs >= 28.0) & (freqs < 165.0)
        mid_mask = (freqs >= 165.0) & (freqs < 2000.0)
        high_mask = (freqs >= 2000.0) & (freqs < 12000.0)
        b_lvl = (
            float(np.clip(np.sqrt(np.mean(mag[bass_mask] ** 2)) * norm_scale * 2.3, 0.0, 1.0))
            if np.any(bass_mask)
            else 0.0
        )
        m_lvl = (
            float(np.clip(np.sqrt(np.mean(mag[mid_mask] ** 2)) * norm_scale * 4.5, 0.0, 1.0))
            if np.any(mid_mask)
            else 0.0
        )
        h_lvl = (
            float(np.clip(np.sqrt(np.mean(mag[high_mask] ** 2)) * norm_scale * 11.0, 0.0, 1.0))
            if np.any(high_mask)
            else 0.0
        )

        def _sm(prev: float, tgt: float, atk: float = 0.55, rel: float = 0.16) -> float:
            return prev + (tgt - prev) * (atk if tgt > prev else rel)

        self.smooth_vol = _sm(self.smooth_vol, vol_norm)
        self.smooth_bass = _sm(self.smooth_bass, b_lvl, 0.65, 0.18)
        self.smooth_mid = _sm(self.smooth_mid, m_lvl, 0.50, 0.16)
        self.smooth_high = _sm(self.smooth_high, h_lvl, 0.55, 0.18)

        # Classic Stage 24-band smoothing
        spec_k = np.where(spec > self.smooth_spec, 0.58, 0.18).astype(np.float32)
        self.smooth_spec = self.smooth_spec + (spec - self.smooth_spec) * spec_k

        # Framerate-independent liquid attack + velvety decay for Settings 72-band EQ
        dt_c = max(0.002, min(0.05, dt))
        atk_k = float(1.0 - math.exp(-dt_c * 26.0))
        rel_k = float(1.0 - math.exp(-dt_c * 7.5))
        eq_k = np.where(eq_spec > self.smooth_eq, atk_k, rel_k).astype(np.float32)
        self.smooth_eq = self.smooth_eq + (eq_spec - self.smooth_eq) * eq_k

    def _update_bpm(self) -> None:
        if len(self._beat_times) < 4:
            return
        times = list(self._beat_times)
        intervals = [times[i] - times[i - 1] for i in range(1, len(times))]
        valid = [iv for iv in intervals if 0.24 <= iv <= 1.5]
        if len(valid) < 3:
            return
        median_iv = float(np.median(valid))
        if median_iv <= 0:
            return
        bpm = 60.0 / median_iv
        while bpm < 68.0:
            bpm *= 2.0
        while bpm > 178.0:
            bpm *= 0.5
        self.bpm = bpm if self.bpm <= 1.0 else (self.bpm * 0.78 + bpm * 0.22)

    def snapshot_for_offset(self, now: float, offset_ms: float) -> Optional[_SpectrumSnapshot]:
        if not self.history:
            return None
        if offset_ms <= 2.0:
            return self.history[-1]
        target_t = now - (offset_ms / 1000.0)
        chosen = self.history[0]
        for snap in reversed(self.history):
            chosen = snap
            if snap.timestamp <= target_t:
                break
        return chosen


class AudioEngine:
    """Manages Global WASAPI capture AND per-pet WASAPI Process Loopback / Device streams."""

    FFT_SIZE = 2048

    def __init__(self) -> None:
        self._pa = pyaudio.PyAudio() if pyaudio is not None else None

        self.devices: List[AudioDevice] = []
        self.windows: List[WindowAudioTarget] = []
        self.current_device: Optional[AudioDevice] = None

        self.audio_mode: str = "global"  # "global" | "per_pet"
        self.sensitivity: float = 1.0
        self.demo_mode: bool = False
        self.error_message: str = ""

        # Global stream & analyzer
        self._global_capture: Optional[_DeviceStreamCapture] = None
        self._global_analyzer = _StreamAnalyzer(44100)
        self._demo_analyzer = _StreamAnalyzer(48000)

        # Shared pool of active per-pet captures keyed by ("window", pid) or ("device", dev_idx)
        self._pet_streams: Dict[Tuple[str, int], Tuple[Any, _StreamAnalyzer]] = {}
        self._pet_source_keys: Dict[
            int, Optional[Tuple[str, int]]
        ] = {}  # pet_idx -> pool key or ("demo", 0) or None (global)

        # Per-pet DSP envelope & peak states
        self._pet_states: Dict[int, _PetBandState] = {}

        # Demo clock
        self._demo_start = time.perf_counter()
        self._demo_last_quarter = -1

        self.refresh_devices()
        self.refresh_windows()

    def refresh_devices(self) -> List[AudioDevice]:
        self.devices = []
        if self._pa is None:
            self.error_message = t("err_pyaudio_missing_demo")
            self.demo_mode = True
            return self.devices

        try:
            wasapi = self._pa.get_host_api_info_by_type(pyaudio.paWASAPI)
            wasapi_idx = wasapi["index"]
            default_in_idx = wasapi.get("defaultInputDevice", -1)

            default_loop_idx = -1
            try:
                default_loop = self._pa.get_default_wasapi_loopback()
                default_loop_idx = default_loop["index"]
            except Exception:
                default_loop_idx = -1

            loopbacks: List[AudioDevice] = []
            inputs: List[AudioDevice] = []

            for i in range(self._pa.get_device_count()):
                info = self._pa.get_device_info_by_index(i)
                if info.get("hostApi") != wasapi_idx:
                    continue
                max_in = int(info.get("maxInputChannels", 0))
                if max_in <= 0:
                    continue
                is_loop = bool(info.get("isLoopbackDevice", False))
                dev = AudioDevice(
                    index=i,
                    name=str(info.get("name", f"Audio {i}")),
                    channels=min(2, max_in),
                    sample_rate=int(info.get("defaultSampleRate", 44100)),
                    is_loopback=is_loop,
                    is_default=(i == default_loop_idx) if is_loop else (i == default_in_idx),
                )
                if is_loop:
                    loopbacks.append(dev)
                else:
                    inputs.append(dev)

            loopbacks.sort(key=lambda d: (not d.is_default, d.name.lower()))
            inputs.sort(key=lambda d: (not d.is_default, d.name.lower()))
            self.devices = loopbacks + inputs
        except Exception as exc:
            self.error_message = t("err_devices", error=exc)

        return self.devices

    def refresh_windows(self) -> List[WindowAudioTarget]:
        self.windows = list_audio_windows()
        return self.windows

    def find_device_by_name(self, name: str) -> Optional[AudioDevice]:
        """Look up a WASAPI device by raw name (preferred) or localized display name."""
        if not name:
            return None
        if not self.devices:
            self.refresh_devices()
        target = name.strip().lower()
        for dev in self.devices:
            if dev.name.strip().lower() == target or dev.display_name.strip().lower() == target:
                return dev
        return None

    def poll_per_pet_auto_reconnect(self, configs: List[PetConfig]) -> List[Tuple[int, str]]:
        """Auto-reattach per-pet window captures when a saved app launches later or restarts with a new PID."""
        if self.audio_mode != "per_pet" or self.demo_mode:
            return []

        needs_check: List[int] = []
        dead_keys: List[Tuple[str, int]] = []
        for idx, cfg in enumerate(configs):
            if cfg.source_kind != "window" or not cfg.source_id:
                continue
            key = self._pet_source_keys.get(idx)
            if key is None or key[0] != "window" or key not in self._pet_streams:
                needs_check.append(idx)
                continue
            cap, _ = self._pet_streams[key]
            pid = int(key[1])
            if (not getattr(cap, "started", False)) or (not _is_pid_running(pid)):
                dead_keys.append(key)
                needs_check.append(idx)

        if not needs_check:
            return []

        # Stop any dead window captures before re-binding
        for dk in set(dead_keys):
            entry = self._pet_streams.pop(dk, None)
            if entry is not None:
                entry[0].stop()
            for pet_i, cur_k in list(self._pet_source_keys.items()):
                if cur_k == dk:
                    self._pet_source_keys[pet_i] = None

        self.refresh_windows()
        reconnected: List[Tuple[int, str]] = []
        for idx in needs_check:
            cfg = configs[idx]
            target_exe = cfg.source_id.lower()
            match = next((w for w in self.windows if w.exe_name.lower() == target_exe), None)
            if match is not None and self.set_pet_window_source(idx, match):
                cfg.source_label = match.display_name
                reconnected.append((idx, match.display_name))

        self._cleanup_unused_pet_streams()
        return reconnected

    def start(self, device: Optional[AudioDevice] = None) -> bool:
        """Start the global audio stream (used in Global mode and as fallback)."""
        self.stop_stream()
        self.error_message = ""

        if self._pa is None:
            self.demo_mode = True
            return False

        if device is None:
            if not self.devices:
                self.refresh_devices()
            if not self.devices:
                self.error_message = t("err_no_device_detected")
                self.demo_mode = True
                return False
            device = self.devices[0]

        cap = _DeviceStreamCapture(self._pa, device, fft_size=self.FFT_SIZE)
        if not cap.start():
            self.error_message = cap.error_message
            self.current_device = None
            return False

        self._global_capture = cap
        self.current_device = device
        self.demo_mode = False
        self._global_analyzer.reset(device.sample_rate)
        for st in self._pet_states.values():
            st.reset()
        return True

    def stop_stream(self) -> None:
        if self._global_capture is not None:
            self._global_capture.stop()
            self._global_capture = None

    # ---- Per-pet source management (Mode Source / Pet) ----

    def _cleanup_unused_pet_streams(self) -> None:
        used_keys = {k for k in self._pet_source_keys.values() if k is not None and k[0] in ("window", "device")}
        for key in list(self._pet_streams.keys()):
            if key not in used_keys:
                cap, _ = self._pet_streams.pop(key)
                cap.stop()

    def set_pet_window_source(self, pet_idx: int, target: WindowAudioTarget) -> bool:
        """Bind a single pet to an isolated WASAPI Process Loopback capture of a Windows application."""
        key = ("window", target.pid)
        if key not in self._pet_streams:
            cap = ProcessLoopbackCapture(target.pid, fft_size=self.FFT_SIZE)
            if not cap.start():
                self.error_message = cap.error_message or t("err_capture_failed", name=target.exe_name)
                return False
            self._pet_streams[key] = (cap, _StreamAnalyzer(ProcessLoopbackCapture.SAMPLE_RATE))

        self._pet_source_keys[pet_idx] = key
        if pet_idx in self._pet_states:
            self._pet_states[pet_idx].reset()
        self._cleanup_unused_pet_streams()
        return True

    def set_pet_device_source(self, pet_idx: int, device: AudioDevice) -> bool:
        """Bind a single pet to a specific WASAPI audio device (Loopback or Microphone/Line-In)."""
        # If this device is already the active global device, reuse it cleanly!
        if self.current_device and device.index == self.current_device.index and self._global_capture is not None:
            self._pet_source_keys[pet_idx] = None
            self._cleanup_unused_pet_streams()
            return True

        key = ("device", device.index)
        if key not in self._pet_streams:
            cap = _DeviceStreamCapture(self._pa, device, fft_size=self.FFT_SIZE)
            if not cap.start():
                self.error_message = cap.error_message
                return False
            self._pet_streams[key] = (cap, _StreamAnalyzer(device.sample_rate))

        self._pet_source_keys[pet_idx] = key
        if pet_idx in self._pet_states:
            self._pet_states[pet_idx].reset()
        self._cleanup_unused_pet_streams()
        return True

    def set_pet_demo_source(self, pet_idx: int) -> None:
        self._pet_source_keys[pet_idx] = ("demo", 0)
        if pet_idx in self._pet_states:
            self._pet_states[pet_idx].reset()
        self._cleanup_unused_pet_streams()

    def set_pet_global_source(self, pet_idx: int) -> None:
        self._pet_source_keys[pet_idx] = None
        if pet_idx in self._pet_states:
            self._pet_states[pet_idx].reset()
        self._cleanup_unused_pet_streams()

    def sync_per_pet_sources_from_configs(self, configs: List[PetConfig]) -> None:
        """Re-establish saved per-pet sources (matching windows by exe_name or devices by display_name)."""
        if self.audio_mode != "per_pet":
            self.stop_all_pet_streams()
            return

        self.refresh_windows()
        valid_indices = set(range(len(configs)))
        for idx in list(self._pet_source_keys.keys()):
            if idx not in valid_indices:
                self._pet_source_keys.pop(idx, None)

        for idx, cfg in enumerate(configs):
            if cfg.source_kind == "demo":
                self.set_pet_demo_source(idx)
            elif cfg.source_kind == "window" and cfg.source_id:
                match = next(
                    (w for w in self.windows if w.exe_name.lower() == cfg.source_id.lower()),
                    None,
                )
                if match is not None:
                    ok = self.set_pet_window_source(idx, match)
                    if ok:
                        cfg.source_label = match.display_name
                else:
                    self.set_pet_global_source(idx)
            elif cfg.source_kind == "device" and cfg.source_id:
                match_d = next(
                    (d for d in self.devices if d.display_name == cfg.source_id or d.name == cfg.source_id),
                    None,
                )
                if match_d is not None:
                    self.set_pet_device_source(idx, match_d)
                else:
                    self.set_pet_global_source(idx)
            else:
                self.set_pet_global_source(idx)

        self._cleanup_unused_pet_streams()

    def stop_all_pet_streams(self) -> None:
        for cap, _ in self._pet_streams.values():
            cap.stop()
        self._pet_streams.clear()
        self._pet_source_keys.clear()

    def close(self) -> None:
        self.stop_all_pet_streams()
        self.stop_stream()
        if self._pa is not None:
            try:
                self._pa.terminate()
            except Exception:
                logger.debug("Error terminating PyAudio", exc_info=True)
            self._pa = None

    def _compute_pet_signal(
        self,
        pet_idx: int,
        cfg: PetConfig,
        analyzer: _StreamAnalyzer,
        dt: float,
        now: float,
    ) -> PetAudioSignal:
        state = self._pet_states.setdefault(pet_idx, _PetBandState())
        snap = analyzer.snapshot_for_offset(now, cfg.timing_offset_ms)
        src_active = bool(analyzer.last_active)

        if snap is None or not snap.audible:
            rel_tau = max(0.001, cfg.release_ms / 1000.0)
            rel_alpha = 1.0 - math.exp(-dt / rel_tau)
            state.envelope += (0.0 - state.envelope) * rel_alpha
            state.prev_raw = 0.0
            return PetAudioSignal(
                raw_level=0.0,
                energy=float(state.envelope),
                peak_hit=False,
                peak_strength=0.0,
                active=state.envelope > 0.035,
                source_active=src_active,
            )

        freqs = snap.freqs
        mag = snap.mag
        lo = int(np.searchsorted(freqs, cfg.freq_min))
        hi = int(np.searchsorted(freqs, cfg.freq_max))
        hi = max(hi, lo + 1)
        hi = min(hi, len(mag))
        lo = min(lo, hi - 1)

        band_mag = mag[lo:hi]
        raw_rms = float(np.sqrt(np.mean(band_mag**2))) if len(band_mag) > 0 else 0.0

        center_hz = math.sqrt(max(20.0, cfg.freq_min) * max(30.0, cfg.freq_max))
        freq_comp = 1.45 * math.pow(center_hz / 40.0, 0.43)
        raw_level = float(np.clip(raw_rms * snap.norm_scale * freq_comp * cfg.sensitivity * self.sensitivity, 0.0, 1.0))

        if raw_level <= cfg.threshold:
            gated = 0.0
        else:
            gated = float(np.clip((raw_level - cfg.threshold) / max(0.05, 1.0 - cfg.threshold), 0.0, 1.0))

        tau = max(0.001, (cfg.attack_ms if gated > state.envelope else cfg.release_ms) / 1000.0)
        alpha = 1.0 - math.exp(-dt / tau)
        state.envelope += (gated - state.envelope) * alpha

        state.energy_hist.append(gated)
        delta = max(0.0, gated - state.prev_raw)
        state.prev_raw = gated

        hist_mean = float(np.mean(state.energy_hist)) if state.energy_hist else 0.0
        min_gap_s = max(0.02, cfg.min_peak_gap_ms / 1000.0)
        peak_hit = False
        peak_strength = 0.0

        onset_score = max(delta * 1.45, max(0.0, gated - hist_mean * 1.10))
        if (
            gated > max(0.05, cfg.peak_threshold * 0.72)
            and onset_score >= max(0.025, cfg.peak_threshold * 0.65)
            and (now - state.last_peak_time) >= min_gap_s
        ):
            peak_hit = True
            state.last_peak_time = now
            peak_strength = float(np.clip(0.35 + 0.65 * gated + onset_score * 0.48, 0.32, 1.0))

        return PetAudioSignal(
            raw_level=raw_level,
            energy=float(state.envelope),
            peak_hit=peak_hit,
            peak_strength=peak_strength,
            active=(gated > 0.02) or (state.envelope > 0.035) or peak_hit,
            source_active=src_active,
        )

    def _update_demo_analyzer(self, dt: float, now: float) -> None:
        bpm = 124.0
        beat_dur = 60.0 / bpm
        elapsed = now - self._demo_start
        beat_pos = elapsed / beat_dur
        beat_phase = beat_pos % 1.0
        quarter = int(beat_pos)
        eighth = int(beat_pos * 2.0)

        new_quarter = quarter != self._demo_last_quarter
        self._demo_last_quarter = quarter

        is_downbeat = (quarter % 4) in (0, 2)
        kick = math.exp(-beat_phase * 8.0) * (1.0 if is_downbeat else 0.78)
        snare = (
            math.exp(-beat_phase * 9.0)
            if (quarter % 4) in (1, 3)
            else (0.14 + 0.12 * max(0.0, math.sin(elapsed * 5.2)))
        )
        hat_phase = (beat_pos * 2.0) % 1.0
        hat = math.exp(-hat_phase * 12.0) * (0.95 if (eighth % 2 == 1) else 0.25)

        freqs = self._demo_analyzer._freqs
        mag = np.zeros_like(freqs)
        mag[(freqs >= 25) & (freqs < 165)] = kick * 0.36
        mag[(freqs >= 165) & (freqs < 2000)] = snare * 0.16
        mag[(freqs >= 2000) & (freqs < 14000)] = hat * 0.075
        self._demo_analyzer.push_demo(mag, bpm, new_quarter, dt, now, self.sensitivity)

    def analyze(
        self,
        dt: float,
        pet_configs: Optional[List[PetConfig]] = None,
        focus_pet_idx: int = 0,
    ) -> AudioFrame:
        """Analyze global & per-pet audio streams and return signals for all configured pets."""
        now = time.perf_counter()
        dt = max(1e-4, min(dt, 0.05))
        configs = pet_configs or []

        need_demo = self.demo_mode or (
            self.audio_mode == "per_pet"
            and any(self._pet_source_keys.get(i) == ("demo", 0) for i in range(len(configs)))
        )
        if need_demo:
            self._update_demo_analyzer(dt, now)

        # Update global capture stream if active
        if not self.demo_mode and self._global_capture is not None:
            ring, last_pkt = self._global_capture.read_ring()
            self._global_analyzer.push_pcm(ring, last_pkt, dt, now, self.sensitivity)

        # Update all active per-pet captures (Process Loopback & per-pet devices)
        if self.audio_mode == "per_pet":
            for cap, analyzer in self._pet_streams.values():
                ring, last_pkt = cap.read_ring()
                analyzer.push_pcm(ring, last_pkt, dt, now, self.sensitivity)

        # Compute signal for each pet from its assigned analyzer!
        pet_sigs: List[PetAudioSignal] = []
        primary_analyzer = self._demo_analyzer if self.demo_mode else self._global_analyzer

        for i, cfg in enumerate(configs):
            if self.audio_mode == "per_pet" and not self.demo_mode:
                key = self._pet_source_keys.get(i)
                if key == ("demo", 0):
                    an = self._demo_analyzer
                elif key is not None and key in self._pet_streams:
                    an = self._pet_streams[key][1]
                else:
                    an = self._global_analyzer
            else:
                an = primary_analyzer

            pet_sigs.append(self._compute_pet_signal(i, cfg, an, dt, now))
            if i == focus_pet_idx:
                primary_analyzer = an

        return AudioFrame(
            volume=float(primary_analyzer.smooth_vol),
            bass=float(primary_analyzer.smooth_bass),
            mid=float(primary_analyzer.smooth_mid),
            high=float(primary_analyzer.smooth_high),
            beat=primary_analyzer.last_beat,
            beat_strength=primary_analyzer.last_beat_strength,
            bpm=float(primary_analyzer.bpm),
            active=primary_analyzer.last_active or any(s.active for s in pet_sigs),
            spectrum=primary_analyzer.smooth_spec.copy(),
            eq_spectrum=primary_analyzer.smooth_eq.copy(),
            pet_signals=pet_sigs,
        )
