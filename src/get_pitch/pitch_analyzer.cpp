/// @file

#include <iostream>
#include <cmath>
#include "pitch_analyzer.h"

using namespace std;

/// Name space of UPC
namespace upc {
  void PitchAnalyzer::autocorrelation(const vector<float> &x, vector<float> &r) const {

    for (unsigned int l = 0; l < r.size(); ++l) {
  		/// \FET Autocorrelació calculada amb el següent algorisme:
        /// - Inicialitzem autocorrelació a 0
        /// - Acumulem el producte creuat
        /// - Dividim el nombre de mostres
        /// \f[
        ///  \frac{1}{N}\sum_{m=0}^{N}x[l]x^*[l-m]
        /// \f]

        r[l] = 0.0F;
        for (unsigned int n = 0; n < x.size()-l; ++n){
            r[l] += x[n] * x[n+l];
        }
    }

    if (r[0] == 0.0F) //to avoid log() and divide zero 
      r[0] = 1e-10; 
  }

  void PitchAnalyzer::set_window(Window win_type) {
    if (frameLen == 0)
      return;

    window.resize(frameLen);

    switch (win_type) {
    case HAMMING:
      /// Implement the Hamming window
      for (unsigned int i = 0; i < frameLen; ++i) {
        window[i] = 0.54F - 0.46F * cos(2.0F * M_PI * i / (frameLen - 1));
      }
      break;
    case RECT:
    default:
      window.assign(frameLen, 1);
    }
  }

  void PitchAnalyzer::set_f0_range(float min_F0, float max_F0) {
    npitch_min = (unsigned int) samplingFreq/max_F0;
    if (npitch_min < 2)
      npitch_min = 2;  // samplingFreq/2

    npitch_max = 1 + (unsigned int) samplingFreq/min_F0;

    //frameLen should include at least 2*T0
    if (npitch_max > frameLen/2)
      npitch_max = frameLen/2;
  }

  bool PitchAnalyzer::unvoiced(float pot, float r1norm, float rmaxnorm) const {
    /// \FET Implement a rule to decide whether the sound is voiced or not.
    /// * You can use the standard features (pot, r1norm, rmaxnorm),
    ///   or compute and use other ones (e.g., zero-crossing rate).

    // Rule: frame is unvoiced (silent) if the autocorrelation at the first secondary maximum
    // is below the threshold (rmaxnorm <= rmaxnorm_threshold), indicating no clear pitch period.
    // Additional conservative checks to avoid false positives on quiet/noisy frames.

    // Primary criterion: second peak not prominent enough
    if (rmaxnorm <= this->rmaxnorm_threshold) {
        return true;  // unvoiced
    }
    
    // Secondary criterion: low local correlation (adjacent samples uncorrelated)
    if (r1norm < 0.75F) {
        return true;  // unvoiced
    }
    
    // Tertiary criterion: very low signal power
    if (pot < -35.0F) {
        return true;  // unvoiced
    }
    
    // Default: consider as voiced
    return false;
  }

  float PitchAnalyzer::compute_pitch(vector<float> & x) const {
    if (x.size() != frameLen)
      return -1.0F;

    //Window input frame
    for (unsigned int i=0; i<x.size(); ++i)
      x[i] *= window[i];

    vector<float> r(npitch_max);

    //Compute correlation
    autocorrelation(x, r);

    vector<float>::const_iterator iR = r.begin(), iRMax = iR;

    /// Find the lag of the maximum value of the autocorrelation away from the origin (first secondary maximum).
    /// The lag range is restricted to lags corresponding to the pitch range (npitch_min to npitch_max).

    iRMax = max_element(iR + npitch_min, iR + npitch_max);

    unsigned int lag = iRMax - r.begin();

    float pot = 10 * log10(r[0]);

    //You can print these (and other) features, look at them using wavesurfer
    //Based on that, implement a rule for unvoiced
    //change to #if 1 and compile
#if 0
    if (r[0] > 0.0F)
      cout << pot << '\t' << r[1]/r[0] << '\t' << r[lag]/r[0] << endl;
#endif
    
    if (unvoiced(pot, r[1]/r[0], r[lag]/r[0]))
      return 0;
    else
      return (float) samplingFreq/(float) lag;
  }
}
