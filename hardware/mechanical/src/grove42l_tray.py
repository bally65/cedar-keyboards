from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42l_tray.step")
def grove42l_tray():
    return tray('Grove42L')


if __name__ == "__main__":
    grove42l_tray()
