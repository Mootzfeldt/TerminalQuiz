import numpy as np
import matplotlib.pyplot as plt

questions = np.loadtxt("questions.txt", dtype = 'str', delimiter = "|", usecols = (0))
answers = np.loadtxt("answers.txt", dtype = 'str', delimiter = "|", usecols = (0, 1, 2, 3, 4, 5, 6, 7))
