from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/duo48r_plate.step")
def duo48r_plate():
    return plate('Duo48R')


if __name__ == "__main__":
    duo48r_plate()
