import serial
import pyautogui

PORT = "COM8"
presenting = False      # shake switches between start and exit

ser = serial.Serial(PORT, 115200, timeout=1)
print("Listening. Click on your PowerPoint window. Ctrl+C here to stop.")

while True:
    line = ser.readline().decode(errors="ignore").strip()
    if not line:
        continue
    gesture = line.split()[0]

    if gesture == "right":
        pyautogui.press("right")        # next slide
    elif gesture == "left":
        pyautogui.press("left")         # previous slide
    elif gesture == "shake":
        pyautogui.press("esc" if presenting else "f5")   # exit / start slideshow
        presenting = not presenting
    else:
        continue                        # ignore "-" and startup messages
    print(line)
