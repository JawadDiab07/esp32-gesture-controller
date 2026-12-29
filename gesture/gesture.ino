#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Chirale_TensorFlowLite.h>
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"
#include "model.h"                        // your trained model

const char* LABELS[] = {"left", "none", "right", "shake"};     // same order as train.py
const float SCALE[] = {40, 40, 40, 9, 9, 9};                   // same as train.py
const int WINDOW = 75;                    // readings the model expects
const int BEFORE = 15;                    // readings kept from before the motion

Adafruit_MPU6050 mpu;
constexpr int ARENA_SIZE = 40 * 1024;     // working memory for the model
alignas(16) uint8_t arena[ARENA_SIZE];
tflite::MicroInterpreter* interpreter;
float samples[WINDOW][6];                 // the newest 75 readings, oldest first
int filled = 0;

void stopWith(const char* message) {
  while (true) { Serial.println(message); delay(1000); }
}

void readSensor() {                       // add one reading, drop the oldest
  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  memmove(samples[0], samples[1], sizeof(samples[0]) * (WINDOW - 1));
  float now[6] = {a.acceleration.x, a.acceleration.y, a.acceleration.z,
                  g.gyro.x, g.gyro.y, g.gyro.z};
  memcpy(samples[WINDOW - 1], now, sizeof(now));
  delay(20);                              // same speed as when you recorded
}

bool moving() {                           // is the newest reading a real movement?
  float* s = samples[WINDOW - 1];
  float acc = sqrtf(s[0] * s[0] + s[1] * s[1] + s[2] * s[2]);
  float gyro = sqrtf(s[3] * s[3] + s[4] * s[4] + s[5] * s[5]);
  return gyro > 1.5 || fabsf(acc - 9.8) > 4.0;
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!mpu.begin()) stopWith("MPU6050 not found, check the wiring");
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);     // same as when recording
  mpu.setGyroRange(MPU6050_RANGE_500_DEG);

  static tflite::AllOpsResolver resolver;
  static tflite::MicroInterpreter net(tflite::GetModel(gesture_model),
                                      resolver, arena, ARENA_SIZE);
  interpreter = &net;
  if (interpreter->AllocateTensors() != kTfLiteOk) stopWith("Model did not load");
  Serial.println("Ready");
}

void loop() {
  readSensor();
  if (filled < WINDOW) { filled++; return; }        // wait for a full buffer
  if (!moving()) return;

  for (int i = 0; i < WINDOW - BEFORE - 1; i++) readSensor();   // rest of the gesture

  float* input = interpreter->input(0)->data.f;
  for (int i = 0; i < WINDOW; i++)
    for (int j = 0; j < 6; j++)
      input[i * 6 + j] = samples[i][j] / SCALE[j];

  unsigned long start = micros();
  if (interpreter->Invoke() != kTfLiteOk) stopWith("Model failed to run");
  unsigned long took = micros() - start;

  float* out = interpreter->output(0)->data.f;
  int best = 0;
  for (int k = 1; k < 4; k++)
    if (out[k] > out[best]) best = k;

  if (best != 1 && out[best] > 0.8) {               // 1 = "none"
    Serial.printf("%s (%.0f%% sure, %.1f ms)\n", LABELS[best], out[best] * 100, took / 1000.0);
  } else {
    Serial.println("-");
  }

  for (int i = 0; i < 40; i++) readSensor();        // pause, so one move counts once
  filled = WINDOW;
}