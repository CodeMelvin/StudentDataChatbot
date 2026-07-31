"""Train and evaluate the intent classification model.

Run from the project root:
    python scripts/train_model.py

The script:
1. Runs a small stratified 5-fold cross-validation grid to select
   hyperparameters by generalization score (not overfitting).
2. Trains the final TF-IDF + Logistic Regression pipeline on an 80/20
   stratified split.
3. Prints a classification report for the held-out test set.
4. Saves the model to models/intent_classifier.pkl.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from chatbot.model import train_and_save_model


if __name__ == "__main__":
    train_and_save_model(verbose=True)
