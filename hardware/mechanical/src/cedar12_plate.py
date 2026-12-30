from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar12_plate.step")
def cedar12_plate():
    return plate('Cedar12')


if __name__ == "__main__":
    cedar12_plate()
