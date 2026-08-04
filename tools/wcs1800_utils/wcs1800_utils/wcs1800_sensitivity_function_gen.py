
# 
# @file wcs1800_sensitivity_function_gen.py
# 
# @copyright This file is a part of the "cvtm" project and is distributed, and
# licensed under "MIT" license.
# 
# @author yorissu
# 
# @date 2024-10-17
# 

import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline


if __name__ == f'__main__':
	x = np.array([-40   , -30   , -20   , -10   , 0    , 10   , 20   , 30   , 40   , 50   , 60   , 70   , 80   , 90   , 100  , 110  , 120  ])
	y = np.array([ 0.909,  0.954,  0.995,  1.011, 1.021, 1.022, 1.016, 1.000, 0.987, 0.967, 0.932, 0.904, 0.873, 0.839, 0.803, 0.763, 0.700])

	spline = CubicSpline(x, y)
	x_smooth = np.linspace(x.min(), x.max(), 500)
	y_smooth = spline(x_smooth)

	new_x_values = np.array([-35, -25, 5, 15, 25, 35, 45])
	new_y_values = spline(new_x_values)
	print("Fitted y-values for new x-values:", new_y_values)
	print(f"Spline Coefficients: {spline.c}")

	plt.scatter(x, y, label='Gamintojo duomenys', color='blue')
	plt.plot(x_smooth, y_smooth, label='Kubinio splaino segmentai', color='red', linewidth=2)
	plt.xlabel("Temperatūra")
	plt.ylabel("Koeficientas")
	plt.tight_layout()
	plt.grid(True)
	plt.legend()
	plt.show()
