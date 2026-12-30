from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar16_plate.step")
def cedar16_plate():
    return plate('Cedar16')


if __name__ == "__main__":
    cedar16_plate()
