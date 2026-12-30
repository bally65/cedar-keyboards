from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/classic87_tray.step")
def classic87_tray():
    return tray('Classic87')


if __name__ == "__main__":
    classic87_tray()
