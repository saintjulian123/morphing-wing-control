import aerosandbox as asb
import matplotlib.pyplot as plt

af = asb.Airfoil("naca2412") # Load an airfoil
af_resampled = af.repanel(n_points=200) # Resample
af_resampled.draw()
plt.show()
