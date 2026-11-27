import sys
import torch
import tensorflow as tf
import numpy as np
import pandas as pd
import sklearn

print("=== ENVIRONNEMENT AI4INDUSTRY ===")

print("Python :", sys.version.split()[0])
print("PyTorch :", torch.__version__)
print("TensorFlow :", tf.__version__)
print("NumPy :", np.__version__)
print("Pandas :", pd.__version__)
print("Scikit-learn :", sklearn.__version__)

# Test de calcul avec NumPy
data = np.array([10, 20, 30, 40, 50])
print("Moyenne NumPy :", np.mean(data))

# Test de calcul avec PyTorch
tensor = torch.tensor([1.0, 2.0, 3.0])
print("Tensor PyTorch :", tensor * 2)

# Vérification du GPU
print("GPU CUDA disponible :", torch.cuda.is_available())

print("=== TEST TERMINE ===")
