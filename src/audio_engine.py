"""Real-time Windows audio capture (WASAPI Loopback & Inputs) + dynamic per-pet FFT analyzer."""

from __future__ import annotations

import math
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from .settings import PetConfig

try:
    import pyaudiowpatch as pyaudio
except ImportError:
    pyaudio = None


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
        prefix = "[Audio PC]" if self.is_loopback else "[Entrée]"
        clean = self.name.replace(" [Loopback]", "").strip()
        return f"{prefix} {clean}"


@dataclass
class PetAudioSignal:
    """Per-pet real-time processed audio signal using that pet's exact DSP settings."""

    raw_level: float = 0.0        # Pre-threshold normalized band level (0..1)
    energy: float = 0.0           # Post-threshold Attack/Release smoothed level (0..1)
    peak_hit: bool = False        # True when onset exceeds peak_threshold & min_peak_gap_ms
    peak_strength: float = 0.0    # 0..1 intensity of peak
    active: bool = False          # True if this pet's band is currently active


@dataclass
class AudioFrame:
    """Global audio frame summary + 24-band visualizer spectrum."""

    volume: float = 0.0
    bass: float = 0.0
    mid: float = 0.0
    high: float = 0.0
    beat: bool = False
    beat_strength: float = 0.0
    bpm: float = 0.0
    active: bool = False
    spectrum: np.ndarray = field(default_factory=lambda: np.zeros(24, dtype=np.float32))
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
        self.energy_hist: deque[float] = deque(maxlen=36)
        self.last_peak_time: float = 0.0

    def reset(self) -> None:
        self.envelope = 0.0
        self.prev_raw = 0.0
        self.energy_hist.clear()
        self.last_peak_time = 0.0


class AudioEngine:
    """Captures PC audio via PyAudioWPatch and computes dynamic per-pet frequency band signals."""

    FFT_SIZE = 2048
    NUM_BANDS = 24

    def __init__(self) -> None:
        self._pa = pyaudio.PyAudio() if pyaudio is not None else None
        self._stream = None
        self._lock = threading.Lock()

        self.devices: List[AudioDevice] = []
        self.current_device: Optional[AudioDevice] = None
        self.sensitivity: float = 1.0  # Global multiplier (combined with per-pet sensitivity)
        self.demo_mode: bool = False
        self.error_message: str = ""

        # Audio ring buffer
        self._sample_rate: int = 44100
        self._channels: int = 2
        self._ring = np.zeros(self.FFT_SIZE, dtype=np.float32)
        self._last_packet_time: float = 0.0

        # Precomputed FFT window & 24-band bin edges
        self._window = np.hanning(self.FFT_SIZE).astype(np.float32)
        self._freqs = np.fft.rfftfreq(self.FFT_SIZE, 1.0 / self._sample_rate).astype(np.float32)
        self._band_bins: List[tuple[int, int]] = []
        self._compute_band_bins(self._sample_rate)

        # Rolling spectrum history for per-pet timing_offset_ms (~1.5s at up to 240fps)
        self._history: deque[_SpectrumSnapshot] = deque(maxlen=360)
        self._pet_states: Dict[int, _PetBandState] = {}

        # Adaptive auto-gain & global BPM estimation
        self._auto_peak = 0.08
        self._bpm_prev_bass = 0.0
        self._bpm_hist: deque[float] = deque(maxlen=40)
        self._beat_times: deque[float] = deque(maxlen=16)
        self._last_beat_time: float = 0.0
        self._bpm: float = 0.0

        # Smoothed global meters
        self._smooth_vol = 0.0
        self._smooth_bass = 0.0
        self._smooth_mid = 0.0
        self._smooth_high = 0.0
        self._smooth_spec = np.zeros(self.NUM_BANDS, dtype=np.float32)

        # Demo beat clock
        self._demo_start = time.perf_counter()
        self._demo_last_quarter = -1

        self.refresh_devices()

    def refresh_devices(self) -> List[AudioDevice]:
        """Discover WASAPI Loopback (PC output) and standard audio input devices."""
        self.devices = []
        if self._pa is None:
            self.error_message = "pyaudiowpatch non installé (mode Démo actif)"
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
            self.error_message = f"Erreur périphériques: {exc}"

        return self.devices

    def _compute_band_bins(self, sample_rate: int) -> None:
        self._freqs = np.fft.rfftfreq(self.FFT_SIZE, 1.0 / sample_rate).astype(np.float32)
        edges = np.geomspace(32.0, min(14000.0, sample_rate * 0.45), self.NUM_BANDS + 1)
        bins: List[tuple[int, int]] = []
        for i in range(self.NUM_BANDS):
            lo = int(np.searchsorted(self._freqs, edges[i]))
            hi = int(np.searchsorted(self._freqs, edges[i + 1]))
            hi = max(hi, lo + 1)
            bins.append((lo, min(hi, len(self._freqs))))
        self._band_bins = bins

    def start(self, device: Optional[AudioDevice] = None) -> bool:
        self.stop_stream()
        self.error_message = ""

        if self._pa is None:
            self.demo_mode = True
            return False

        if device is None:
            if not self.devices:
                self.refresh_devices()
            if not self.devices:
                self.error_message = "Aucun périphérique audio détecté"
                self.demo_mode = True
                return False
            device = self.devices[0]

        self._sample_rate = device.sample_rate
        self._channels = max(1, device.channels)
        self._compute_band_bins(self._sample_rate)

        with self._lock:
            self._ring.fill(0.0)
            self._last_packet_time = 0.0

        def _callback(in_data, frame_count, time_info, status):
            if in_data:
                samples = np.frombuffer(in_data, dtype=np.float32)
                if self._channels > 1 and len(samples) >= self._channels:
                    samples = samples.reshape(-1, self._channels).mean(axis=1)
                n = len(samples)
                if n > 0:
                    with self._lock:
                        if n >= self.FFT_SIZE:
                            self._ring[:] = samples[-self.FFT_SIZE :]
                        else:
                            self._ring[:-n] = self._ring[n:]
                            self._ring[-n:] = samples
                        self._last_packet_time = time.perf_counter()
            return (None, pyaudio.paContinue)

        try:
            self._stream = self._pa.open(
                format=pyaudio.paFloat32,
                channels=self._channels,
                rate=self._sample_rate,
                input=True,
                input_device_index=device.index,
                frames_per_buffer=512,
                stream_callback=_callback,
            )
            self._stream.start_stream()
            self.current_device = device
            self.demo_mode = False
            self._reset_trackers()
            return True
        except Exception as exc:
            self.error_message = f"Impossible d'ouvrir {device.name}: {exc}"
            self.current_device = None
            return False

    def _reset_trackers(self) -> None:
        self._auto_peak = 0.08
        self._history.clear()
        self._bpm_hist.clear()
        self._beat_times.clear()
        self._bpm = 0.0
        for st in self._pet_states.values():
            st.reset()

    def stop_stream(self) -> None:
        if self._stream is not None:
            try:
                if self._stream.is_active():
                    self._stream.stop_stream()
                self._stream.close()
            except Exception:
                pass
            self._stream = None

    def close(self) -> None:
        self.stop_stream()
        if self._pa is not None:
            try:
                self._pa.terminate()
            except Exception:
                pass
            self._pa = None

    def _get_snapshot_for_offset(self, now: float, offset_ms: float) -> Optional[_SpectrumSnapshot]:
        if not self._history:
            return None
        # Positive timing offset delays the pet reaction by offset_ms
        if offset_ms <= 2.0:
            return self._history[-1]
        target_t = now - (offset_ms / 1000.0)
        # Walk backwards from newest to find closest snapshot <= target_t
        chosen = self._history[0]
        for snap in reversed(self._history):
            chosen = snap
            if snap.timestamp <= target_t:
                break
        return chosen

    def _compute_pet_signal(self, pet_idx: int, cfg: PetConfig, dt: float, now: float) -> PetAudioSignal:
        state = self._pet_states.setdefault(pet_idx, _PetBandState())
        snap = self._get_snapshot_for_offset(now, cfg.timing_offset_ms)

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
            )

        freqs = snap.freqs
        mag = snap.mag
        lo = int(np.searchsorted(freqs, cfg.freq_min))
        hi = int(np.searchsorted(freqs, cfg.freq_max))
        hi = max(hi, lo + 1)
        hi = min(hi, len(mag))
        lo = min(lo, hi - 1)

        band_mag = mag[lo:hi]
        raw_rms = float(np.sqrt(np.mean(band_mag ** 2))) if len(band_mag) > 0 else 0.0

        # Perceptual treble tilt compensation so 20-165 Hz, 165-2k Hz, and 2k-14k Hz have balanced levels
        center_hz = math.sqrt(max(20.0, cfg.freq_min) * max(30.0, cfg.freq_max))
        # ~2.2 at 60 Hz, ~4.8 at 600 Hz, ~11.0 at 5000 Hz
        freq_comp = 1.45 * math.pow(center_hz / 40.0, 0.43)

        raw_level = float(np.clip(raw_rms * snap.norm_scale * freq_comp * cfg.sensitivity * self.sensitivity, 0.0, 1.0))

        # Apply threshold gate (0..0.95)
        if raw_level <= cfg.threshold:
            gated = 0.0
        else:
            gated = float(np.clip((raw_level - cfg.threshold) / max(0.05, 1.0 - cfg.threshold), 0.0, 1.0))

        # Real exponential Attack / Release envelope follower (ms)
        if gated > state.envelope:
            tau = max(0.001, cfg.attack_ms / 1000.0)
        else:
            tau = max(0.001, cfg.release_ms / 1000.0)
        alpha = 1.0 - math.exp(-dt / tau)
        state.envelope += (gated - state.envelope) * alpha

        # Peak detection governed by peak_threshold (0..1) and min_peak_gap_ms (20..2000 ms)
        state.energy_hist.append(gated)
        delta = max(0.0, gated - state.prev_raw)
        state.prev_raw = gated

        hist_mean = float(np.mean(state.energy_hist)) if state.energy_hist else 0.0
        min_gap_s = max(0.02, cfg.min_peak_gap_ms / 1000.0)
        peak_hit = False
        peak_strength = 0.0

        # Trigger peak when onset rise OR jump above rolling mean exceeds peak_threshold
        onset_score = max(delta * 1.45, max(0.0, gated - hist_mean * 1.08))
        if gated > max(0.04, cfg.peak_threshold * 0.7) and onset_score >= max(0.02, cfg.peak_threshold * 0.65):
            if (now - state.last_peak_time) >= min_gap_s:
                peak_hit = True
                state.last_peak_time = now
                peak_strength = float(np.clip(0.35 + 0.65 * gated + onset_score * 0.5, 0.3, 1.0))

        return PetAudioSignal(
            raw_level=raw_level,
            energy=float(state.envelope),
            peak_hit=peak_hit,
            peak_strength=peak_strength,
            active=(gated > 0.02) or (state.envelope > 0.035) or peak_hit,
        )

    def _synthesize_demo_snapshot(self, now: float) -> tuple[_SpectrumSnapshot, float, bool]:
        """Generate a realistic multi-band synthetic FFT spectrum at 124 BPM."""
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
        snare = math.exp(-beat_phase * 9.0) if (quarter % 4) in (1, 3) else (0.14 + 0.12 * max(0.0, math.sin(elapsed * 5.2)))
        hat_phase = (beat_pos * 2.0) % 1.0
        hat = math.exp(-hat_phase * 12.0) * (0.95 if (eighth % 2 == 1) else 0.25)

        freqs = self._freqs
        mag = np.zeros_like(freqs)
        # Sub & kick (25 - 165 Hz)
        mag[(freqs >= 25) & (freqs < 165)] = kick * 0.36
        # Low-mids / snare / chord body (165 - 2000 Hz)
        mag[(freqs >= 165) & (freqs < 2000)] = snare * 0.16
        # Highs / hi-hats / shimmer (2000 - 14000 Hz)
        mag[(freqs >= 2000) & (freqs < 14000)] = hat * 0.075

        snap = _SpectrumSnapshot(timestamp=now, freqs=freqs, mag=mag, norm_scale=1.0, audible=True)
        return snap, bpm, new_quarter

    def analyze(self, dt: float, pet_configs: Optional[List[PetConfig]] = None) -> AudioFrame:
        """Analyze live audio (or Demo groove) and compute signals for every configured pet."""
        now = time.perf_counter()
        dt = max(1e-4, min(dt, 0.05))
        configs = pet_configs or []

        if self.demo_mode:
            snap, bpm, new_quarter = self._synthesize_demo_snapshot(now)
            self._history.append(snap)
            freqs = snap.freqs
            mag = snap.mag
            norm_scale = snap.norm_scale
            audible = True
            vol_norm = float(np.clip(np.max(mag) * 2.4, 0.0, 1.0))
            self._bpm = bpm
            global_beat = new_quarter
            global_beat_str = 0.85 if new_quarter else 0.0
        else:
            with self._lock:
                ring_copy = self._ring.copy()
                last_pkt = self._last_packet_time

            silent_timeout = (now - last_pkt) > 0.18 if last_pkt > 0 else True
            if silent_timeout:
                snap = _SpectrumSnapshot(
                    timestamp=now,
                    freqs=self._freqs,
                    mag=np.zeros_like(self._freqs),
                    norm_scale=1.0,
                    audible=False,
                )
                self._history.append(snap)
                decay = math.exp(-dt * 9.0)
                self._smooth_vol *= decay
                self._smooth_bass *= decay
                self._smooth_mid *= decay
                self._smooth_high *= decay
                self._smooth_spec *= decay
                if now - self._last_beat_time > 3.0:
                    self._bpm *= math.exp(-dt * 2.5)
                    if self._bpm < 20.0:
                        self._bpm = 0.0
                pet_sigs = [self._compute_pet_signal(i, cfg, dt, now) for i, cfg in enumerate(configs)]
                return AudioFrame(
                    volume=float(self._smooth_vol),
                    bass=float(self._smooth_bass),
                    mid=float(self._smooth_mid),
                    high=float(self._smooth_high),
                    bpm=float(self._bpm),
                    active=self._smooth_vol > 0.04,
                    spectrum=self._smooth_spec.copy(),
                    pet_signals=pet_sigs,
                )

            ring_copy -= float(np.mean(ring_copy))
            rms = float(np.sqrt(np.mean(ring_copy * ring_copy)))
            noise_floor = 0.0022
            audible = rms >= noise_floor
            if not audible:
                rms = 0.0

            if rms > self._auto_peak:
                self._auto_peak = self._auto_peak * 0.65 + rms * 0.35
            else:
                self._auto_peak = max(0.035, self._auto_peak * (1.0 - min(0.2, dt * 0.22)))

            windowed = ring_copy * self._window
            mag = (np.abs(np.fft.rfft(windowed)) / (self.FFT_SIZE * 0.5)).astype(np.float32)
            freqs = self._freqs
            norm_scale = 1.0 / max(self._auto_peak, 0.025)
            vol_norm = float(np.clip((rms * norm_scale) * self.sensitivity, 0.0, 1.0))

            snap = _SpectrumSnapshot(timestamp=now, freqs=freqs, mag=mag, norm_scale=norm_scale, audible=audible)
            self._history.append(snap)

            # Global BPM tracker from bass energy
            bass_mask = (freqs >= 28.0) & (freqs < 165.0)
            b_raw = float(np.sqrt(np.mean(mag[bass_mask] ** 2))) * norm_scale * 2.3 if np.any(bass_mask) else 0.0
            b_clamped = float(np.clip(b_raw, 0.0, 1.0))
            self._bpm_hist.append(b_clamped)
            b_delta = max(0.0, b_clamped - self._bpm_prev_bass)
            self._bpm_prev_bass = b_clamped
            b_mean = float(np.mean(self._bpm_hist)) if self._bpm_hist else 0.0

            global_beat = False
            global_beat_str = 0.0
            if audible and b_clamped > max(0.22, b_mean * 1.18) and b_delta > 0.07:
                if (now - self._last_beat_time) >= 0.24:
                    global_beat = True
                    global_beat_str = float(np.clip(0.35 + 0.65 * b_clamped, 0.35, 1.0))
                    self._last_beat_time = now
                    self._beat_times.append(now)
                    self._update_bpm()

            if now - self._last_beat_time > 3.5:
                self._bpm *= math.exp(-dt * 2.0)
                if self._bpm < 20.0:
                    self._bpm = 0.0

        # 24-band visualizer spectrum
        spec = np.zeros(self.NUM_BANDS, dtype=np.float32)
        for i, (lo, hi) in enumerate(self._band_bins):
            if hi > lo:
                boost = 2.0 + (i / self.NUM_BANDS) * 9.5
                val = float(np.sqrt(np.mean(mag[lo:hi] ** 2))) * norm_scale * boost * self.sensitivity
                spec[i] = float(np.clip(math.pow(max(0.0, val), 0.8), 0.0, 1.0))

        # Summary Bass / Mid / High for ambient visuals
        bass_mask = (freqs >= 28.0) & (freqs < 165.0)
        mid_mask = (freqs >= 165.0) & (freqs < 2000.0)
        high_mask = (freqs >= 2000.0) & (freqs < 12000.0)
        b_lvl = float(np.clip(np.sqrt(np.mean(mag[bass_mask] ** 2)) * norm_scale * 2.3, 0.0, 1.0)) if np.any(bass_mask) else 0.0
        m_lvl = float(np.clip(np.sqrt(np.mean(mag[mid_mask] ** 2)) * norm_scale * 4.5, 0.0, 1.0)) if np.any(mid_mask) else 0.0
        h_lvl = float(np.clip(np.sqrt(np.mean(mag[high_mask] ** 2)) * norm_scale * 11.0, 0.0, 1.0)) if np.any(high_mask) else 0.0

        def _sm(prev: float, tgt: float, atk: float = 0.55, rel: float = 0.16) -> float:
            k = atk if tgt > prev else rel
            return prev + (tgt - prev) * k

        self._smooth_vol = _sm(self._smooth_vol, vol_norm)
        self._smooth_bass = _sm(self._smooth_bass, b_lvl, 0.65, 0.18)
        self._smooth_mid = _sm(self._smooth_mid, m_lvl, 0.50, 0.16)
        self._smooth_high = _sm(self._smooth_high, h_lvl, 0.55, 0.18)

        spec_k = np.where(spec > self._smooth_spec, 0.58, 0.18).astype(np.float32)
        self._smooth_spec = self._smooth_spec + (spec - self._smooth_spec) * spec_k

        # Compute per-pet independent DSP signals!
        pet_sigs = [self._compute_pet_signal(i, cfg, dt, now) for i, cfg in enumerate(configs)]

        return AudioFrame(
            volume=float(self._smooth_vol),
            bass=float(self._smooth_bass),
            mid=float(self._smooth_mid),
            high=float(self._smooth_high),
            beat=global_beat,
            beat_strength=global_beat_str,
            bpm=float(self._bpm),
            active=audible or (self._smooth_vol > 0.045),
            spectrum=self._smooth_spec.copy(),
            pet_signals=pet_sigs,
        )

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
        if self._bpm <= 1.0:
            self._bpm = bpm
        else:
            self._bpm = self._bpm * 0.78 + bpm * 0.22
