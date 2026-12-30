from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42l_plate.step")
def grove42l_plate():
    return plate('Grove42L')


if __name__ == "__main__":
    grove42l_plate()
