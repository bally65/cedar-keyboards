from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42r_plate.step")
def grove42r_plate():
    return plate('Grove42R')


if __name__ == "__main__":
    grove42r_plate()
