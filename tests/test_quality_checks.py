import numpy as np

from src.quality_checks import estimate_silence_ratio


def test_silence_ratio_all_silent():
    audio = np.zeros(1000)
    ratio = estimate_silence_ratio(audio)
    assert ratio == 1.0


def test_silence_ratio_not_silent():
    audio = np.ones(1000) * 0.5
    ratio = estimate_silence_ratio(audio)
    assert ratio == 0.0


def test_silence_ratio_mixed_audio():
    audio = np.concatenate([np.zeros(500), np.ones(500) * 0.5])
    ratio = estimate_silence_ratio(audio)
    assert ratio == 0.5