from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/flux61_plate.step")
def flux61_plate():
    return plate('Flux61')


if __name__ == "__main__":
    flux61_plate()
