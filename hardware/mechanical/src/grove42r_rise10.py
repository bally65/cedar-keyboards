from cadgen import step
from geometry import params, tray, plate, outline, cradle


@step(out="../STEP/grove42r_rise10.step")
def grove42r_rise10():
    return cradle('Grove42R',10)


if __name__ == "__main__":
    grove42r_rise10()
