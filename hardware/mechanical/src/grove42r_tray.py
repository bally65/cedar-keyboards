from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42r_tray.step")
def grove42r_tray():
    return tray('Grove42R')


if __name__ == "__main__":
    grove42r_tray()
