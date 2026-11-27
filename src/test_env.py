import sys
import torch
import tensorflow as tf
import pandas as pd
import sklearn
import jupyter
import ipykernel

print(f"Python version      : {sys.version.split()[0]}")
print(f"PyTorch version     : {torch.__version__}")
print(f"TensorFlow version  : {tf.__version__}")
print(f"Pandas version      : {pd.__version__}")
print(f"Scikit-learn version: {sklearn.__version__}")
print(f"IPykernel version   : {ipykernel.__version__}")
print("Environnement AI4Industry prêt !")