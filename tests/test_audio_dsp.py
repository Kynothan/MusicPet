"""Unit tests for headless audio DSP (FFT band extraction, timing offset, demo mode)."""

from __future__ import annotations

import numpy as np

from src.audio_engine import AudioEngine, _StreamAnalyzer
from src.settings import PetConfig, make_default_pets


def _sine_pcm(freq_hz: float, sample_rate: int = 48000, n_samples: int = 2048, amp: float = 0.6) -> np.ndarray:
    t = np.arange(n_samples, dtype=np.float32) / float(sample_rate)
    return (amp * np.sin(2.0 * np.pi * freq_hz * t)).astype(np.float32)


def test_stream_analyzer_separates_bass_and_treble_sine_waves() -> None:
    analyzer = _StreamAnalyzer(sample_rate=48000)
    bass_pcm = _sine_pcm(80.0, amp=0.5)
    for i in range(10):
        ts = 100.0 + i * 0.016
        analyzer.push_pcm(bass_pcm, last_pkt=ts, dt=0.016, now=ts, global_sens=1.0)
    assert analyzer.last_active is True
    assert analyzer.smooth_bass > analyzer.smooth_high

    analyzer.reset(48000)
    treble_pcm = _sine_pcm(5000.0, amp=0.5)
    for i in range(10):
        ts = 200.0 + i * 0.016
        analyzer.push_pcm(treble_pcm, last_pkt=ts, dt=0.016, now=ts, global_sens=1.0)
    assert analyzer.last_active is True
    assert analyzer.smooth_high > analyzer.smooth_bass


def test_stream_analyzer_timing_offset_returns_historical_snapshot() -> None:
    analyzer = _StreamAnalyzer(sample_rate=48000)
    pcm = _sine_pcm(120.0, amp=0.4)
    for i in range(20):
        ts = 10.0 + i * 0.02  # 20ms steps -> 400ms history
        analyzer.push_pcm(pcm, last_pkt=ts, dt=0.02, now=ts, global_sens=1.0)

    latest = analyzer.snapshot_for_offset(now=10.38, offset_ms=0.0)
    delayed = analyzer.snapshot_for_offset(now=10.38, offset_ms=200.0)
    assert latest is not None and delayed is not None
    assert delayed.timestamp < latest.timestamp


def test_audio_engine_demo_mode_drives_all_pet_signals() -> None:
    engine = AudioEngine()
    try:
        engine.demo_mode = True
        pets: list[PetConfig] = make_default_pets(3)
        frame = None
        for _ in range(30):
            frame = engine.analyze(1 / 60.0, pets, focus_pet_idx=0)
        assert frame is not None
        assert frame.active is True
        assert frame.bpm >= 100.0
        assert len(frame.pet_signals) == 3
        assert len(frame.spectrum) == 24
        assert len(frame.eq_spectrum) == 72
        assert any(sig.energy > 0.0 for sig in frame.pet_signals)
    finally:
        engine.close()
