#!/usr/bin/env python3
"""
Generador de gràfiques per a la Pràctica 3: estimación de pitch.

Genera les tres gràfiques:
  1. grafica1_senyal_autocorrelacio.png
     -> senyal temporal (30 ms) i autocorrelació amb primer màxim secundari
  2. grafica2_caracteristiques_sonoro_sordo.png
     -> features pot / r1norm / rmaxnorm per tram (desplaçament 15 ms)
  3. grafica3_comparacio_pitch.png
     -> comparació get_pitch vs referència (prueba.wav)

Prerequisits:
    pip install numpy matplotlib
"""
import sys
import numpy as np
import matplotlib
matplotlib.use('Agg')  # mode sense capgraph (sense X11 display)
import matplotlib.pyplot as plt
import wave

SR = 20000  # sample rate de la senyal (prueba.wav)


def load_signal(filename='prueba.wav'):
    """Carrega la senyal wav i la normalitza."""
    with wave.open(filename, 'rb') as wf:
        nframes = wf.getnframes()
        signal = np.frombuffer(wf.readframes(nframes), dtype=np.int16).astype(np.float32)
    max_abs = np.max(np.abs(signal))
    if max_abs > 0:
        signal = signal / max_abs
    return signal


def frame_features(signal, sr, frame_len, frame_shift, min_lag, max_lag):
    """Calcula les característiques per a cada tram."""
    times = []
    pot = []
    r1norm = []
    rmaxnorm = []
    for start in range(0, len(signal) - frame_len, frame_shift):
        seg = signal[start:start + frame_len]
        r = np.correlate(seg, seg, mode='full')
        r = r[len(seg) - 1:]
        if r[0] > 0:
            r = r / r[0]
        else:
            r = np.zeros_like(r)

        pot.append(10 * np.log10(max(r[0], 1e-10)))
        r1norm.append(r[1] / max(r[0], 1e-10) if len(r) > 1 else 0)

        max_lag_safe = min(max_lag, len(r) - 1)
        if max_lag_safe >= min_lag and len(r) > min_lag:
            search = r[min_lag:max_lag_safe + 1]
            if len(search) > 0:
                lag_rel = np.argmax(search)
                lag = min_lag + lag_rel
                rmaxnorm.append(r[lag] / max(r[0], 1e-10) if lag < len(r) else 0)
            else:
                rmaxnorm.append(0.0)
        else:
            rmaxnorm.append(0.0)

        times.append(start / sr * 1000)  # ms

    return np.array(times), np.array(pot), np.array(r1norm), np.array(rmaxnorm)


def generate_grafica1():
    """Grafa 1: senyal temporal (30 ms) i autocorrelació amb primer màxim secundari."""
    print("Generant grafica1_senyal_autocorrelacio.png ...")

    signal = load_signal()
    sr = SR
    frame_len = int(0.030 * sr)

    # Cercar un segment sonor (primer frame on la referència té pitch > 0)
    try:
        ref = np.loadtxt('prueba.f0ref')[1:-1]
        voiced_idx = np.where(ref > 0)[0]
        first_voiced = int(voiced_idx[0]) if len(voiced_idx) > 0 else 0
    except Exception:
        first_voiced = 0

    frame_shift = int(0.015 * sr)
    start_sample = max(0, first_voiced * frame_shift)

    segment = signal[start_sample:start_sample + frame_len]
    if len(segment) < frame_len:
        start_sample = max(0, len(signal) - frame_len)
        segment = signal[start_sample:start_sample + frame_len]

    t = np.arange(len(segment)) / sr * 1000  # ms

    # Autocorrelació normalitzada
    r = np.correlate(segment, segment, mode='full')
    r = r[len(segment) - 1:]
    r = r / r[0]

    # Primer màxim secundari en rang 50-500 Hz
    min_lag = max(1, int(sr / 500))
    max_lag = min(int(sr / 50), len(r) - 1)
    search_range = r[min_lag:max_lag + 1]
    peak_rel = int(np.argmax(search_range))
    peak_lag = min_lag + peak_rel
    peak_val = float(search_range[peak_rel])
    pitch = sr / peak_lag if peak_lag > 0 else 0.0

    lags_ms = np.arange(len(r)) / sr * 1000  # ms

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))

    # Subplot 1: senyal temporal
    ax1.plot(t, segment, 'b-', linewidth=0.8)
    ax1.set_xlabel('Temps (ms)')
    ax1.set_ylabel('Amplitud')
    ax1.set_title(
        f'Senyal temporal (30 ms) - Pitch estimat: {pitch:.1f} Hz '
        f'(periode: {peak_lag / sr * 1000:.2f} ms)'
    )
    ax1.grid(True, alpha=0.3)
    ax1.axvline(x=peak_lag / sr * 1000, color='r', linestyle='--',
                label=f'Periode T0={peak_lag / sr * 1000:.2f} ms')
    ax1.axvline(x=0, color='r', linestyle='--', alpha=0.5)
    ax1.legend(loc='upper right')

    # Subplot 2: autocorrelació
    ax2.plot(lags_ms[:max_lag + 1], r[:max_lag + 1], 'b-', linewidth=0.8)
    ax2.set_xlabel('Lag (ms)')
    ax2.set_ylabel('Autocorrelació normalitzada')
    ax2.set_title(
        f'Autocorrelació - Primer màxim secundari a {peak_lag / sr * 1000:.2f} ms '
        f'(r={peak_val:.3f})'
    )
    ax2.grid(True, alpha=0.3)
    ax2.axvline(x=peak_lag / sr * 1000, color='r', linestyle='--',
                label=f'Màxim secundari: {peak_lag / sr * 1000:.2f} ms')
    ax2.axvline(x=0, color='k', linestyle='-', alpha=0.3)
    ax2.set_xlim(0, lags_ms[max_lag])
    ax2.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig('grafica1_senyal_autocorrelacio.png', dpi=150)
    plt.close(fig)
    print("  Guardat: grafica1_senyal_autocorrelacio.png")
    return True


def generate_grafica2():
    """Grafa 2: característiques per a la decisió sonoro/sordo (desplaçament 15 ms)."""
    print("Generant grafica2_caracteristiques_sonoro_sordo.png ...")

    signal = load_signal()
    sr = SR
    frame_len = int(0.030 * sr)   # 30 ms
    frame_shift = int(0.015 * sr) # 15 ms
    min_lag = int(sr / 500)       # 500 Hz
    max_lag = int(sr / 50)        # 50 Hz

    times, pot, r1norm, rmaxnorm = frame_features(
        signal, sr, frame_len, frame_shift, min_lag, max_lag
    )

    fig, axes = plt.subplots(4, 1, figsize=(12, 10), sharex=True)
    fig.suptitle(
        'Característiques per a la decisió sonoro/sordo '
        '(30 ms finestra, 15 ms desplaçament)',
        fontsize=14
    )

    # Panel 1: senyal temporal (mostra resum)
    ax = axes[0]
    plot_len = min(len(signal), len(times) * frame_shift + frame_len)
    ax.plot(signal[:plot_len], 'b-', alpha=0.5, linewidth=0.5)
    ax.set_ylabel('Senyal')
    ax.set_ylim(-1.1, 1.1)
    ax.grid(True, alpha=0.3)
    ax.set_title('Senyal temporal (prueba.wav)')

    # Panel 2: potència (dB)
    ax = axes[1]
    ax.plot(times, pot, 'g-', linewidth=0.8)
    ax.axhline(y=-35, color='r', linestyle='--', alpha=0.7,
               label='Llindar potència (-35 dB)')
    ax.set_ylabel('pot = 10·log10(r[0]) [dB]')
    ax.set_ylim(-60, 15)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')

    # Panel 3: r1norm
    ax = axes[2]
    ax.plot(times, r1norm, 'b-', linewidth=0.8)
    ax.axhline(y=0.75, color='r', linestyle='--', alpha=0.7,
               label='Llindar r1norm (0.75)')
    ax.set_ylabel('r1norm = r[1]/r[0]')
    ax.set_ylim(-1.1, 1.1)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')

    # Panel 4: rmaxnorm
    ax = axes[3]
    ax.plot(times, rmaxnorm, 'm-', linewidth=0.8)
    ax.axhline(y=0.4, color='r', linestyle='--', alpha=0.7,
               label='Llindar rmaxnorm (0.4)')
    ax.set_ylabel('rmaxnorm = r[lag]/r[0]')
    ax.set_xlabel('Temps (ms)')
    ax.set_ylim(-0.1, 1.1)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='lower right')

    plt.tight_layout()
    plt.savefig('grafica2_caracteristiques_sonoro_sordo.png', dpi=150)
    plt.close(fig)
    print("  Guardat: grafica2_caracteristiques_sonoro_sordo.png")
    return True


def generate_grafica3():
    """Grafa 3: comparació get_pitch vs referència (prueba.wav)."""
    print("Generant grafica3_comparacio_pitch.png ...")

    # Carregar resultats
    try:
        our_f0 = np.loadtxt('prueba.f0')[1:-1]
        print(f"  Nostre estimador frames: {len(our_f0)}")
    except Exception as e:
        print(f"  Advertència: No s'ha pogut carregar prova.f0: {e}")
        our_f0 = None

    try:
        ref = np.loadtxt('prueba.f0ref')[1:-1]
    except Exception as e:
        print(f"  Error carregant prova.f0ref: {e}")
        return False

    # Times per als frames (desplaçament 15 ms)
    signal = load_signal()
    sr = SR
    frame_shift = int(0.015 * sr)
    times = np.arange(len(ref)) * frame_shift / sr * 1000  # ms

    n = min(len(ref), len(our_f0) if our_f0 is not None else 0, len(times))
    times = times[:n]
    ref_trim = ref[:n]
    our_f0 = our_f0[:n] if our_f0 is not None else np.zeros(n)

    fig, ax = plt.subplots(figsize=(12, 5))

    mask_ref = ref_trim > 0
    ax.plot(times[mask_ref], ref_trim[mask_ref], 'ko', markersize=3,
            label='Referència (ground truth)', alpha=0.7)

    mask_ours = our_f0 > 0
    ax.plot(times[mask_ours], our_f0[mask_ours], 'b-', linewidth=1.2,
            label='get_pitch (rmaxnorm=0.4)', alpha=0.8)

    ax.set_xlabel('Temps (ms)')
    ax.set_ylabel('F0 (Hz)')
    ax.set_title('Comparació estimació pitch: get_pitch vs referència (prueba.wav)')
    ax.set_ylim(0, 600)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')

    plt.tight_layout()
    plt.savefig('grafica3_comparacio_pitch.png', dpi=150)
    plt.close(fig)
    print("  Guardat: grafica3_comparacio_pitch.png")
    return True


if __name__ == '__main__':
    print("=" * 60)
    print("Generador de gràfiques - Pràctica 3 (estimació de pitch)")
    print("=" * 60)

    ok1 = generate_grafica1()
    ok2 = generate_grafica2()
    ok3 = generate_grafica3()

    print()
    print("=" * 60)
    if ok1 and ok2 and ok3:
        print("Totes les gràfiques generades correctament!")
        print("Fitxers:")
        print("  - grafica1_senyal_autocorrelacio.png")
        print("  - grafica2_caracteristiques_sonoro_sordo.png")
        print("  - grafica3_comparacio_pitch.png")
    else:
        print("Alguna gràfica fallida. Revisa els missatges anterior.")
    print("=" * 60)