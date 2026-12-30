from cadgen import step
from geometry import sample


@step(out="../STEP/grove42_sample.step")
def grove42_sample():
    return sample()


if __name__ == "__main__":
    grove42_sample()
