
from pathlib import Path

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

from utils.preprocessing import clean_text


BASE_DIR = Path(__file__).resolve().parent

DATASET_PATH = BASE_DIR / "dataset" / "jobs.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_PATH = MODEL_DIR / "scam_model.pkl"


def main():
    print("Loading dataset...")

    data = pd.read_csv(DATASET_PATH)

    data = data.fillna("")

    print("Total records:", len(data))

    data["combined_text"] = (
        data["job_title"].astype(str)
        + " "
        + data["company"].astype(str)
        + " "
        + data["description"].astype(str)
        + " "
        + data["contact_email"].astype(str)
    )

    data["combined_text"] = data["combined_text"].apply(
        clean_text
    )

    X = data["combined_text"]

    y = data["label"].astype(int)

    if y.nunique() < 2:
        raise ValueError(
            "Dataset must contain genuine and scam examples."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.25,
        random_state=42,
        stratify=y,
    )

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
            ),
        ),
        (
            "classifier",
            RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                class_weight="balanced",
            ),
        ),
    ])

    print("Training model...")

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    accuracy = accuracy_score(
        y_test,
        predictions,
    )

    print("\nAccuracy:", round(accuracy, 4))

    print(
        classification_report(
            y_test,
            predictions,
            zero_division=0,
        )
    )

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    joblib.dump(
        model,
        MODEL_PATH,
    )

    print("\nModel saved:", MODEL_PATH)


if __name__ == "__main__":
    main()
