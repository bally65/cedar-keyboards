"""Reference assembly with 18 degree display modules."""

from cadgen import step
from glide_stack import pair
import reach_fit as fit


@step(out="../CAD/STEP/grove42_glide.step")
def grove42_glide():
    return pair(fit.defaults())


if __name__ == "__main__":
    grove42_glide()
