from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar60_plate.step")
def cedar60_plate():
    return plate('Cedar60')


if __name__ == "__main__":
    cedar60_plate()
