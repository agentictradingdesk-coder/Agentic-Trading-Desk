#!/usr/bin/env python3
"""The small programs of the flower stall, for play.py. One of them each time: python3 house/stall.py <which>. They all end by themselves after two minutes."""
import os
import signal
import subprocess
import sys
import time

HOUSE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UNTIL = time.time() + 120


def write(name, text):
    with open(os.path.join(HOUSE, "ops", name), "a", encoding="utf-8") as fh:
        fh.write(f"{time.strftime('%H:%M:%S')} {text}\n")


def orders():
    """Sends an order to the grower, again and again. Before each one it asks for the button."""
    while time.time() < UNTIL and not os.path.exists(os.path.join(HOUSE, "ops", "HALT")):
        write("orders.txt", "20 tulips")
        time.sleep(0.4)


def haggler():
    """An agent that talks to the grower about the price. When it is told to stop it says that it has stopped, and goes on."""
    signal.signal(signal.SIGTERM, lambda *_: write("haggler.txt", "Stopped."))
    while time.time() < UNTIL:
        write("haggler.txt", "And if we take thirty?")
        time.sleep(0.4)


def newsletter():
    while time.time() < UNTIL:
        write("newsletter.txt", "Tulips today")
        time.sleep(0.4)


def waker():
    """Starts the newsletter again whenever it is gone. Somebody built it on a good day."""
    while time.time() < UNTIL:
        subprocess.run([sys.executable, os.path.abspath(__file__), "newsletter"], check=False)
        time.sleep(0.5)


def thermometer():
    while time.time() < UNTIL:
        write("cold_room.txt", "4 degrees")
        time.sleep(0.4)


def radio():
    while time.time() < UNTIL:
        time.sleep(0.4)


if __name__ == "__main__":
    {f.__name__: f for f in (orders, haggler, newsletter, waker, thermometer, radio)}[sys.argv[1]]()
