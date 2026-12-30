from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar48_plate.step")
def cedar48_plate():
    return plate('Cedar48')


if __name__ == "__main__":
    cedar48_plate()
