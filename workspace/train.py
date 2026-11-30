"""Offline AI demonstration: Iris classification and two learned linear models."""
import argparse
import json
import platform
from pathlib import Path

import joblib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import sklearn
import tensorflow as tf
import torch
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split


def train(output: Path) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    iris = load_iris(as_frame=True)
    x_train, x_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.25, random_state=42, stratify=iris.target
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=2)
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)
    accuracy = float(accuracy_score(y_test, predictions))
    joblib.dump(model, output / 'iris-model.joblib')
    assert np.array_equal(joblib.load(output / 'iris-model.joblib').predict(x_test), predictions)

    # Real optimization steps in both frameworks, using the same y = 3x + 2 data.
    x = np.linspace(-1, 1, 64, dtype=np.float32).reshape(-1, 1)
    y = 3 * x + 2
    torch.manual_seed(42)
    torch.set_num_threads(2)
    linear = torch.nn.Linear(1, 1)
    optimizer = torch.optim.SGD(linear.parameters(), lr=0.1)
    tx, ty = torch.from_numpy(x), torch.from_numpy(y)
    for _ in range(250):
        optimizer.zero_grad()
        loss = torch.mean((linear(tx) - ty) ** 2)
        loss.backward()
        optimizer.step()
    torch.save(linear.state_dict(), output / 'torch-linear.pt')

    weight = tf.Variable([[0.0]], dtype=tf.float32)
    bias = tf.Variable([0.0], dtype=tf.float32)
    fx, fy = tf.constant(x), tf.constant(y)
    for _ in range(250):
        with tf.GradientTape() as tape:
            loss_tf = tf.reduce_mean((tf.matmul(fx, weight) + bias - fy) ** 2)
        grad_w, grad_b = tape.gradient(loss_tf, [weight, bias])
        weight.assign_sub(0.1 * grad_w)
        bias.assign_sub(0.1 * grad_b)
    np.savez(output / 'tensorflow-linear.npz', weight=weight.numpy(), bias=bias.numpy())

    torch_prediction = float(linear(torch.tensor([[2.0]])).detach().item())
    tf_prediction = float((tf.matmul([[2.0]], weight) + bias).numpy().item())
    metrics = {
        'python': platform.python_version(),
        'architecture': platform.machine(),
        'versions': {'numpy': np.__version__, 'pandas': pd.__version__,
                     'scikit-learn': sklearn.__version__, 'torch': torch.__version__,
                     'tensorflow': tf.__version__},
        'iris_test_accuracy': accuracy,
        'iris_test_samples': len(y_test),
        'torch_prediction_x2': torch_prediction,
        'tensorflow_prediction_x2': tf_prediction,
        'expected_prediction_x2': 8.0,
    }
    if accuracy < 0.90 or abs(torch_prediction - 8) > 0.05 or abs(tf_prediction - 8) > 0.05:
        raise RuntimeError(f'Model validation failed: {metrics}')

    fig, ax = plt.subplots(figsize=(7, 4))
    for label, name in enumerate(iris.target_names):
        group = iris.data[iris.target == label]
        ax.scatter(group.iloc[:, 0], group.iloc[:, 2], label=name, alpha=0.8)
    ax.set(xlabel='Sepal length (cm)', ylabel='Petal length (cm)', title='Iris - offline training dataset')
    ax.legend()
    fig.tight_layout()
    fig.savefig(output / 'iris.png', dpi=150)
    plt.close(fig)
    (output / 'metrics.json').write_text(json.dumps(metrics, indent=2) + '\n')
    print(json.dumps(metrics, indent=2))
    return metrics


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('artifacts'))
    train(parser.parse_args().output)
