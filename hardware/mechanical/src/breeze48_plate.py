from cadgen import step
from geometry import params, tray, plate, outline


@step(out="../STEP/breeze48_plate.step")
def breeze48_plate():
    return plate('Breeze48')


if __name__ == "__main__":
    breeze48_plate()
