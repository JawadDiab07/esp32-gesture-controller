# ESP32 Gesture Slide Controller

Control a presentation with hand gestures. A small neural network runs on the ESP32 itself and sends only the gesture name to the laptop.


https://github.com/user-attachments/assets/22ba555e-c553-4cfd-a565-078ec0801ad9


| Gesture | Action |
| --- | --- |
| Swipe right | Next slide |
| Swipe left | Previous slide |
| Shake | Start or exit the slideshow |

## How it works

1. An MPU6050 measures acceleration and rotation about 50 times per second.
2. When the ESP32 detects movement, it takes a window of 75 readings (about 1.5 s).
3. A 1D convolutional neural network (TensorFlow Lite Micro) classifies it as left, right, shake or none.
4. A Python script reads the result over USB and presses the matching key.

## Results

| Measure | Result |
| --- | --- |
| Offline test accuracy | 100% (66 recordings held back from training) |
| Live test | 29/30 (10 each of left, right and shake) |
| Inference time on ESP32 | about 18 ms |
| Model size | about 26 KB |

The model was trained on 300 recordings from one person (90 left, 90 right, 60 shake, 60 none), so accuracy for other users has not been tested.

In the first live test, some left swipes were read as right. Recording 30 more examples each of left and right, then retraining, fixed this.

## Hardware

- ESP32 (NodeMCU ESP-32S)
- MPU6050 (GY-521)
- Breadboard, jumper wires, USB cable

| MPU6050 | ESP32 |
| --- | --- |
| VCC | 3V3 |
| GND | GND |
| SCL | GPIO 22 |
| SDA | GPIO 21 |

## Files

| File | Purpose |
| --- | --- |
| `read_sensor/read_sensor.ino` | Streams sensor values for recording |
| `record.py` | Saves gesture recordings as CSV files |
| `train.py` | Trains the model and creates `model.h` |
| `gesture/gesture.ino` | Runs the model on the ESP32 |
| `gesture/model.h` | The trained model |
| `slides.py` | Turns gestures into key presses |

## How to run

1. Install the Arduino IDE, the ESP32 board package, and the libraries **Adafruit MPU6050** and **Chirale_TensorFlowLite**.
2. Install the Python packages with Python 3.12: `pip install tensorflow numpy scikit-learn pyserial pyautogui`
3. Upload `gesture.ino` to the ESP32.
4. Close the Serial Monitor, run `python slides.py`, and click on your presentation window.

The serial port is set to `COM8` in `record.py` and `slides.py`. Change it to match your computer.

To use your own gestures, upload `read_sensor.ino`, run `record.py` for each gesture, run `train.py`, copy the new `model.h` into the `gesture` folder, and upload again.

## Acknowledgement

The code was written with help from an AI assistant. I built the hardware, recorded the data, and trained and tested the system.
