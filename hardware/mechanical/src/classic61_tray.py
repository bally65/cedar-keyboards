from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/classic61_tray.step")
def classic61_tray():
    return tray('Classic61')


if __name__ == "__main__":
    classic61_tray()
