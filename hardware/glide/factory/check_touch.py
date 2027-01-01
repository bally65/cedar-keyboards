"""Temporary CircuitPython code.py. Local console only. No HID output or logging."""

import time, touchio, board
from hardware import HW
from surface import Sensors, pin_order, SAMPLES


def main():
    inputs = []
    try:
        names = pin_order(HW)
        print("Glide electrode order viewed from the front", HW["side"], names)
        print("Keep fingers clear for two seconds.")
        time.sleep(2)
        for x in names:
            inputs.append(touchio.TouchIn(getattr(board, x)))
        sensor = Sensors()

        def read():
            return [pin.raw_value for pin in inputs]

        for _ in range(SAMPLES):
            sensor.position(read())
            time.sleep(0.006)
        print("Baseline", sensor.zero)
        print("Detection margins", sensor.gate)
        print("E1..E6 deltas / pitch position 0 to 5 / -1 idle / -2 invalid. Ctrl+C to stop.")
        while True:
            v = read()
            q = sensor.position(v)
            print([int(v[i] - sensor.zero[i]) for i in range(6)], q)
            time.sleep(0.05)
    finally:
        for i in inputs:
            i.deinit()


main()
