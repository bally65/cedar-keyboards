from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/duo48l_plate.step")
def duo48l_plate():
    return plate('Duo48L')


if __name__ == "__main__":
    duo48l_plate()
