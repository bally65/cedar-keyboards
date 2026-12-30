from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/flux61_tray.step")
def flux61_tray():
    return tray('Flux61')


if __name__ == "__main__":
    flux61_tray()
