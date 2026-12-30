from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42r_rise05.step")
def grove42r_rise05():
    return cradle('Grove42R',5)


if __name__ == "__main__":
    grove42r_rise05()
