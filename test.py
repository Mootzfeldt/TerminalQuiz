import numpy as np
import matplotlib.pyplot as plt

X,Y = np.meshgrid(np.arange(-20, 21, 2), np.arange(-20, 21, 2))
U = -10*X
V = -Y
plt.quiver(X,Y,U,V)
plt.show()