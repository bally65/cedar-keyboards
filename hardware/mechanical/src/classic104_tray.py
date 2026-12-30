from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/classic104_tray.step")
def classic104_tray():
    return tray('Classic104')


if __name__ == "__main__":
    classic104_tray()
