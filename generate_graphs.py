#!/usr/bin/env python3
"""Generate graphs for P3 pitch estimation practice."""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import wave

SR = 20000  # sample rate de la senyal (prueba.wav)


def load_signal(filename='prueba.wav'):
    with wave.open(filename, 'rb') as wf:
        nframes = wf.getnframes()
        signal = np.frombuffer(wf.readframes(nframes), dtype=np.int16).astype(np.float32)
    max_abs = np.max(np.abs(signal))
    return signal / max_abs if max_abs > 0 else signal


def frame_features(signal, sr, frame_len, frame_shift, min_lag, max_lag):
    times, pot, r1norm, rmaxnorm = [], [], [], []
    for start in range(0, len(signal) - frame_len, frame_shift):
        seg = signal[start:start + frame_len]
        if len(seg) < frame_len:
            continue  # skip if too short
        r = np.correlate(seg, seg, mode='full')[len(seg) - 1:]
        if r[0] <= 0:
            pot.append(0.0)
            r1norm.append(0.0)
            rmaxnorm.append(0.0)
            times.append(start / sr * 1000)
            continue
        pot.append(10 * np.log10(max(r[0], 1e-10)))
        r = r / r[0]
        r1norm.append(r[1] / max(r[0], 1e-10) if len(r) > 1 else 0.0)
        times.append(start / sr * 1000)

        ml = min(max_lag, len(r) - 1)
        if ml >= min_lag and len(r) > min_lag:
            lag_rel = np.argmax(r[min_lag:max_lag + 1])
            lag = min_lag + lag_rel
            rmaxnorm.append(r[lag] / max(r[0], 1e-10) if lag < len(r) else 0.0)
        else:
            rmaxnorm.append(0.0)

    return np.array(times), np.array(pot), np.array(r1norm), np.array(rmaxnorm)


def generate_grafica1():

    signal = load_signal()
    frame_len = int(0.030 * SR)
    frame_shift = int(0.015 * SR)

    # Find a voiced segment from the reference
    try:
        ref = np.loadtxt('prueba.f0ref')[1:-1]
        voiced = np.where(ref > 0)[0]
        first_voiced = int(voiced[0]) if len(voiced) > 0 else 0
    except Exception:
        first_voiced = 0

    start_sample = max(0, first_voiced * frame_shift)
    segment = signal[start_sample:start_sample + frame_len]
    if len(segment) < frame_len:
        start_sample = max(0, len(signal) - frame_len)
        segment = signal[start_sample:start_sample + frame_len]
    
    # Ensure we have enough samples for autocorrelation
    if len(segment) < 10:
        segment = signal[:frame_len] if len(signal) >= frame_len else signal
        start_sample = 0

    t = np.arange(len(segment)) / SR * 1000  # ms

    r = np.correlate(segment, segment, mode='full')[len(segment) - 1:]
    if r[0] <= 0:
        r = np.zeros_like(segment)
    else:
        r = r / r[0]  # Normalize to avoid division by zero

    lags_ms = np.arange(len(r)) / SR * 1000  # ms

    min_lag = max(1, int(SR / 500))
    max_lag = min(int(SR / 50), len(r) - 1)
    s = r[min_lag:max_lag + 1]
    if len(s) == 0:
        peak_lag = 0
        peak_val = 0.0
        pitch = 0.0
    else:
        peak_rel = int(np.argmax(s))
        peak_lag = min_lag + peak_rel
        peak_val = float(s[peak_rel])
        pitch = SR / peak_lag if peak_lag > 0 else 0.0

    lags_ms = np.arange(len(r)) / SR * 1000  # ms

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

    # Subplot 1: signal temporal
    ax1.plot(t, segment, 'b-', linewidth=0.8)
    ax1.set_xlabel('Time (ms)')
    ax1.set_ylabel('Amplitude')
    ax1.set_title(
        f'Signal (30 ms) - Pitch: {pitch:.1f} Hz (period: {peak_lag / SR * 1000:.2f} ms)'
    )
    ax1.grid(True, alpha=0.3)
    ax1.axvline(x=peak_lag / SR * 1000, color='r', linestyle='--',
                label=f'Period T0={peak_lag / SR * 1000:.2f} ms')
    ax1.axvline(x=0, color='r', linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right')

    # Subplot 2: autocorrelation
    ax2.plot(lags_ms[:max_lag + 1], r[:max_lag + 1], 'b-', linewidth=0.8)
    ax2.set_xlabel('Lag (ms)')
    ax2.set_ylabel('Normalized autocorrelation')
    ax2.set_title(
        f'Autocorrelation - First secondary max at {peak_lag / SR * 1000:.2f} ms (r={peak_val:.3f})'
    )
    ax2.grid(True, alpha=0.3)
    ax2.axvline(x=peak_lag / SR * 1000, color='r', linestyle='--',
                label=f'Secondary max: {peak_lag / SR * 1000:.2f} ms')
    ax2.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    ax2.set_xlim(0, lags_ms[max_lag])
    ax2.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig('grafica1_senyal_autocorrelacio.png', dpi=150)
    plt.close(fig)
    return True


def generate_grafica2():

    signal = load_signal()
    frame_len = int(0.030 * SR)
    frame_shift = int(0.015 * SR)
    times, pot, r1norm, rmaxnorm = frame_features(
        signal, SR, frame_len, frame_shift, int(SR / 500), int(SR / 50)
    )

    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    fig.suptitle('Features for voiced/unvoiced decision (30 ms window, 15 ms shift)', fontsize=14)

    # Panel 1: signal (aligned with time axis of other panels)
    axes[0].plot(times, signal[:len(times) * frame_shift:frame_shift][:len(times)],
                 'b-', alpha=0.5, linewidth=0.5)
    axes[0].set_ylabel('Signal')
    axes[0].set_ylim(-1.1, 1.1)
    axes[0].grid(True, alpha=0.3)
    axes[0].set_title('Signal (prueba.wav)')

    # Panel 2: power
    axes[1].plot(times, pot, 'g-', linewidth=0.8)
    axes[1].axhline(y=-35, color='r', linestyle='--', alpha=0.7,
                    label='Power threshold (-35 dB)')
    axes[1].set_ylabel('pot = 10*log10(r[0]) [dB]')
    axes[1].set_ylim(-60, 15)
    axes[1].grid(True, alpha=0.3)
    axes[1].legend(loc='lower right')

    # Panel 3: r1norm
    axes[2].plot(times, r1norm, 'b-', linewidth=0.8)
    axes[2].axhline(y=0.75, color='r', linestyle='--', alpha=0.7,
                    label='r1norm threshold (0.75)')
    axes[2].set_ylabel('r1norm = r[1]/r[0]')
    axes[2].set_ylim(-1.1, 1.1)
    axes[2].grid(True, alpha=0.3)
    axes[2].legend(loc='lower right')

    # Panel 4: rmaxnorm
    axes[3].plot(times, rmaxnorm, 'm-', linewidth=0.8)
    axes[3].axhline(y=0.4, color='r', linestyle='--', alpha=0.7,
                    label='rmaxnorm threshold (0.4)')
    axes[3].set_ylabel('rmaxnorm = r[lag]/r[0]')
    axes[3].set_xlabel('Time (ms)')
    axes[3].set_ylim(-0.1, 1.1)
    axes[3].grid(True, alpha=0.3)
    axes[3].legend(loc='lower right')

    plt.tight_layout()
    plt.savefig('grafica2_caracteristiques_sonoro_sordo.png', dpi=150)
    plt.close(fig)


def generate_grafica3():

    try:
        our_f0 = np.loadtxt('prueba.f0')[1:-1]
    except Exception as e:
        our_f0 = None

    try:
        ref = np.loadtxt('prueba.f0ref')[1:-1]
    except Exception as e:
        return False

    times = np.arange(len(ref)) * int(0.015 * SR) / SR * 1000  # ms
    n = min(len(ref), len(our_f0) if our_f0 is not None else 0, len(times))
    times = times[:n]
    ref_trim = ref[:n]
    our_f0 = our_f0[:n] if our_f0 is not None else np.zeros(n)

    fig, ax = plt.subplots(figsize=(12, 5))

    ax.plot(times[ref_trim > 0], ref_trim[ref_trim > 0], 'ko', markersize=3,
            label='Reference (ground truth)', alpha=0.7)

    ax.plot(times[our_f0 > 0], our_f0[our_f0 > 0], 'b-', linewidth=1.2,
            label='get_pitch (rmaxnorm=0.4)', alpha=0.8)

    ax.set_xlabel('Time (ms)')
    ax.set_ylabel('F0 (Hz)')
    ax.set_title('Pitch estimation: get_pitch vs reference (prueba.wav)')
    ax.set_ylim(0, 600)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig('grafica3_comparacio_pitch.png', dpi=150)
    plt.close(fig)


if __name__ == '__main__':
    generate_grafica1()
    generate_grafica2()
    generate_grafica3()
