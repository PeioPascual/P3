/// @file
/// Pitch estimation analyzer implementation.
/// Implements autocorrelation, Hamming window, pitch estimation,
/// and voiced/unvoiced decision based on acoustic features.

#include <iostream>
#include <cmath>
#include "pitch_analyzer.h"

using namespace std;

namespace upc {

/// Computes autocorrelation r[l] = sum_{n=0}^{N-l-1} x[n] * x[n+l]
void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {
    for (unsigned int l = 0; l < r.size(); ++l) {
        r[l] = 0.0F;
        for (unsigned int n = 0; n < x.size() - l; ++n) {
            r[l] += x[n] * x[n + l];
        }
    }

    if (r[0] == 0.0F) {  // avoid log() and divide-by-zero
        r[0] = 1e-10F;
    }
}

/// Sets the window function for frame preprocessing.
/// Supported: HAMMING (default), RECT (rectangular).
void PitchAnalyzer::set_window(Window win_type) {
    if (frameLen == 0) return;

    window.resize(frameLen);

    switch (win_type) {
    case HAMMING:
        for (unsigned int i = 0; i < frameLen; ++i) {
            window[i] = 0.54F - 0.46F * cos(2.0F * M_PI * i / (frameLen - 1));
        }
        break;
    case RECT:
    default:
        window.assign(frameLen, 1.0F);
    }
}

/// Sets the pitch frequency range [min_F0, max_F0] in Hz.
/// Computes the corresponding lag range (npitch_min, npitch_max).
void PitchAnalyzer::set_f0_range(float min_F0, float max_F0) {
    npitch_min = (unsigned int) (samplingFreq / max_F0);
    if (npitch_min < 2) npitch_min = 2;  // at least 2 lags

    npitch_max = 1 + (unsigned int) (samplingFreq / min_F0);
    if (npitch_max > frameLen / 2) npitch_max = frameLen / 2;
}

/// Voiced/unvoiced decision based on three features:
/// - rmaxnorm = r[lag] / r[0] (normalized autocorrelation at lag)
/// - r1norm   = r[1] / r[0] (normalized autocorrelation at lag-1)
/// - pot      = 10 * log10(r[0]) (signal power in dB)
///
/// Primary:   rmaxnorm <= rmaxnorm_threshold  -> unvoiced
/// Secondary: r1norm < 0.75                    -> unvoiced
/// Tertiary:  pot < -35.0 dB                   -> unvoiced
/// Default: voiced
bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
    if (rmaxnorm <= rmaxnorm_threshold) {
        return true;
    }
    if (r1norm < 0.75F) {
        return true;
    }
    if (pot < -35.0F) {
        return true;
    }
    return false;
}

/// Estimates the pitch period of a frame.
/// Pre-processes with window, computes autocorrelation,
/// finds the first secondary maximum in the pitch range,
/// and applies the voiced/unvoiced decision.
/// @return Pitch frequency in Hz, or 0 if unvoiced. Returns -1 if input size mismatch.
float PitchAnalyzer::compute_pitch(vector<float> &x) const {
    if (x.size() != frameLen) return -1.0F;

    // Apply window function
    for (unsigned int i = 0; i < x.size(); ++i) {
        x[i] *= window[i];
    }

    vector<float> r(npitch_max);
    autocorrelation(x, r);

    // Find first secondary maximum in pitch range [npitch_min, npitch_max]
    auto iR = r.begin();
    auto iRMax = max_element(iR + npitch_min, iR + npitch_max);
    unsigned int lag = static_cast<unsigned int> (iRMax - r.begin());

    float pot = 10.0F * log10(r[0]);

    // Voiced/unvoiced decision
    if (unvoiced(pot, r[1] / max(r[0], 1e-10F), r[lag] / max(r[0], 1e-10F))) {
        return 0.0F;
    } else {
        return static_cast<float> (samplingFreq) / static_cast<float> (lag);
    }
}

} // namespace upc
