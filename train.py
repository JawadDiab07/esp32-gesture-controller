import glob
import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.metrics import confusion_matrix

LABELS = ["left", "none", "right", "shake"]
SCALE = np.array([40, 40, 40, 9, 9, 9], dtype=np.float32)   # keeps values near -1..1

# 1. load the recordings
X, y = [], []
for index, label in enumerate(LABELS):
    good = 0
    for path in glob.glob(f"{label}/*.csv"):
        data = np.loadtxt(path, delimiter=",", dtype=np.float32, ndmin=2)
        if data.shape == (75, 6):            # skip broken recordings
            X.append(data / SCALE)
            y.append(index)
            good += 1
    print(f"{label}: {good} recordings")
X, y = np.array(X), np.array(y)

# 2. hold back 20% for testing
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

# 3. make shifted copies, so gestures can start earlier or later
rng = np.random.default_rng(42)
copies, copy_labels = [X_train], [y_train]
for _ in range(5):
    copies.append(np.array(
        [np.roll(x, rng.integers(-10, 11), axis=0) for x in X_train]))
    copy_labels.append(y_train)
X_train, y_train = np.concatenate(copies), np.concatenate(copy_labels)

# 4. a small neural network
tf.keras.utils.set_random_seed(42)
model = tf.keras.Sequential([
    tf.keras.layers.Input(shape=(75, 6)),
    tf.keras.layers.Conv1D(8, 5, activation="relu"),
    tf.keras.layers.MaxPooling1D(2),
    tf.keras.layers.Conv1D(16, 5, activation="relu"),
    tf.keras.layers.MaxPooling1D(2),
    tf.keras.layers.Flatten(),
    tf.keras.layers.Dropout(0.3),
    tf.keras.layers.Dense(16, activation="relu"),
    tf.keras.layers.Dense(len(LABELS), activation="softmax"),
])
model.compile(optimizer="adam", loss="sparse_categorical_crossentropy",
              metrics=["accuracy"])

# 5. train and test
model.fit(X_train, y_train, epochs=40, batch_size=16, verbose=2)
predictions = model.predict(X_test, verbose=0).argmax(axis=1)
print(f"\nTEST ACCURACY: {np.mean(predictions == y_test) * 100:.1f}%")
print("Rows = real gesture, columns = guess:", LABELS)
print(confusion_matrix(y_test, predictions, labels=range(len(LABELS))))

# 6. save a small version for the ESP32
model.save("gesture_model.keras")
tflite = tf.lite.TFLiteConverter.from_keras_model(model).convert()
with open("model.h", "w") as f:
    f.write("alignas(16) const unsigned char gesture_model[] = {")
    f.write(",".join(str(b) for b in tflite))
    f.write("};\n")
print(f"Saved model.h ({len(tflite)} bytes)")
