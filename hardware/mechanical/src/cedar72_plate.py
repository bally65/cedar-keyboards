from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/cedar72_plate.step")
def cedar72_plate():
    return plate('Cedar72')


if __name__ == "__main__":
    cedar72_plate()
