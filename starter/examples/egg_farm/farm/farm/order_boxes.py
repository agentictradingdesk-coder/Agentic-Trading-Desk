"""Order egg boxes for tomorrow: python3 farm/order_boxes.py <store> <weather> <number> <to>. The factory is a file here: outside/factory.txt."""
import os
import sys

store, weather, number, out = sys.argv[1:]
with open(store, encoding="utf-8") as fh:
    eggs = int(fh.read().split()[-1])
rain = False
if os.path.exists(weather):
    with open(weather, encoding="utf-8") as fh:
        rain = "rain" in fh.read()
boxes = eggs // 10 // (2 if rain else 1)                 # in the rain, half as many people come
with open("outside/factory.txt", "a", encoding="utf-8") as fh:
    fh.write(f"{number}\t{boxes} boxes\n")
with open(out, "w", encoding="utf-8") as fh:
    fh.write(f"{number}: {boxes} boxes" + ("" if os.path.exists(weather) else ", the weather is not known") + "\n")
