import os, serial, time

PORT = "COM8"
label = input("Gesture name (left, right, shake, none): ")
os.makedirs(label, exist_ok=True)

ser = serial.Serial(PORT, 115200, timeout=1)
time.sleep(2)   # let the board restart

count = int(input("How many recordings? "))
for i in range(count):
    input(f"{i+1}/{count}: press Enter, then do the gesture")
    ser.reset_input_buffer()
    ser.readline()                       # skip a partial line
    rows = []
    while len(rows) < 75:                # about 1.5 seconds
        line = ser.readline().decode(errors="ignore").strip()
        if line.count(",") == 5:
            rows.append(line)
    with open(f"{label}/{label}_{int(time.time()*1000)}.csv", "w") as f:
        f.write("\n".join(rows))
    print("saved")
