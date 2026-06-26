import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.utils.class_weight import compute_class_weight
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.callbacks import EarlyStopping
from tensorflow.keras.layers import Dense, Dropout, Input
from tensorflow.keras.models import Sequential
from tensorflow.keras.utils import to_categorical


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "data", "gesture_dataset.csv")
MODELS_DIR = os.path.join(BASE_DIR, "models")
OUTPUTS_DIR = os.path.join(BASE_DIR, "outputs")
MODEL_PATH = os.path.join(MODELS_DIR, "gesture_model.keras")
LABELS_PATH = os.path.join(MODELS_DIR, "label_classes.npy")


def build_model(input_dim, output_dim):
    model = Sequential(
        [
            Input(shape=(input_dim,)),
            Dense(128, activation="relu"),
            Dropout(0.3),
            Dense(64, activation="relu"),
            Dropout(0.3),
            Dense(output_dim, activation="softmax"),
        ]
    )
    model.compile(optimizer="adam", loss="categorical_crossentropy", metrics=["accuracy"])
    return model


def main():
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError("Dataset not found. Run collect_data.py first.")

    os.makedirs(MODELS_DIR, exist_ok=True)
    os.makedirs(OUTPUTS_DIR, exist_ok=True)

    df = pd.read_csv(DATASET_PATH)
    if df.empty:
        raise ValueError("Dataset is empty. Collect samples before training.")

    X = df.drop(columns=["label"]).astype("float32").values
    y = df["label"].values

    class_counts = df["label"].value_counts().sort_index()
    print("Class counts:")
    for label_name, count in class_counts.items():
        print(f"  {label_name}: {count}")

    encoder = LabelEncoder()
    y_encoded = encoder.fit_transform(y)
    y_one_hot = to_categorical(y_encoded)

    X_train, X_test, y_train, y_test, y_train_idx, y_test_idx = train_test_split(
        X,
        y_one_hot,
        y_encoded,
        test_size=0.2,
        random_state=42,
        stratify=y_encoded,
    )

    model = build_model(X.shape[1], y_one_hot.shape[1])
    class_weight_values = compute_class_weight(
        class_weight="balanced",
        classes=np.unique(y_train_idx),
        y=y_train_idx,
    )
    class_weight = {
        int(class_index): float(weight)
        for class_index, weight in zip(np.unique(y_train_idx), class_weight_values)
    }
    early_stopping = EarlyStopping(
        monitor="val_loss",
        patience=10,
        restore_best_weights=True,
    )

    history = model.fit(
        X_train,
        y_train,
        validation_split=0.2,
        epochs=60,
        batch_size=32,
        callbacks=[early_stopping],
        class_weight=class_weight,
        verbose=1,
    )

    predictions = model.predict(X_test, verbose=0)
    predicted_labels = np.argmax(predictions, axis=1)
    accuracy = accuracy_score(y_test_idx, predicted_labels)

    print(f"Test Accuracy: {accuracy:.4f}")
    print("\nClassification Report:\n")
    print(classification_report(y_test_idx, predicted_labels, target_names=encoder.classes_))

    model.save(MODEL_PATH)
    np.save(LABELS_PATH, encoder.classes_)

    cm = confusion_matrix(y_test_idx, predicted_labels)
    plt.figure(figsize=(8, 6))
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        xticklabels=encoder.classes_,
        yticklabels=encoder.classes_,
    )
    plt.title("Confusion Matrix")
    plt.xlabel("Predicted")
    plt.ylabel("Actual")
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, "confusion_matrix.png"))
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(history.history["accuracy"], label="train_accuracy")
    plt.plot(history.history["val_accuracy"], label="val_accuracy")
    plt.title("Training Accuracy")
    plt.xlabel("Epoch")
    plt.ylabel("Accuracy")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, "training_accuracy.png"))
    plt.close()

    plt.figure(figsize=(8, 5))
    plt.plot(history.history["loss"], label="train_loss")
    plt.plot(history.history["val_loss"], label="val_loss")
    plt.title("Training Loss")
    plt.xlabel("Epoch")
    plt.ylabel("Loss")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUTPUTS_DIR, "training_loss.png"))
    plt.close()

    with open(os.path.join(OUTPUTS_DIR, "metrics.txt"), "w", encoding="utf-8") as file:
        file.write("Class Counts:\n")
        for label_name, count in class_counts.items():
            file.write(f"{label_name}: {count}\n")
        file.write("\n")
        file.write(f"Test Accuracy: {accuracy:.4f}\n\n")
        file.write(
            classification_report(
                y_test_idx,
                predicted_labels,
                target_names=encoder.classes_,
            )
        )

    print(f"\nModel saved to: {MODEL_PATH}")
    print(f"Labels saved to: {LABELS_PATH}")
    print("Evaluation plots saved in outputs/")


if __name__ == "__main__":
    main()
