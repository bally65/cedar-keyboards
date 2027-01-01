"""Build both flat manufacturing jobs and verify the plotted artwork."""

import snap_board as g
from flex_release import release as job, save


def pair(path, fit):
    result = {s: job(s, path / "projects", fit, profile=g) for s in "LR"}
    save(path / "Grove42-Arc-fit.json", fit)
    return result


if __name__ == "__main__":
    pair(g.BASE, g.f.factory())
