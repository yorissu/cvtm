
## Approach:
Since the data seems to have a peak near x=0x=0 and decreases symmetrically on both sides, we could try a custom function that models the data more accurately. One possible approach is to use a modified Gaussian or even a Lorentzian function, which is often used to model data with peaks and tails.

## Modified Gaussian Function
Since the standard Gaussian function didn't capture the peak values, a modified Gaussian or Lorentzian could perform better when capturing the peak and tail behavior of the data.

The modified Gaussian function looks like this:
y = A * exp(−pow((x - μ), 2) / (2 * pow(σ, 2))) + C

Where:
- A is the amplitude (height of the peak)
- μ is the mean (center of the peak)
- σ is the standard deviation (controls the width)
- C is a constant to control the baseline offset (to handle values near the tail)
