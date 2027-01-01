"""Form one continuous FPC with 22 local backers. The assembled stack is 1.60 mm."""

from cadgen import build123d as bd
from snap_board import circuit
from flex_form import core, backed


def formed_board(m):
    pcb = circuit(m)
    return bd.Compound(label="Snap " + m["side"] + " FPC", children=[core(m, pcb), *backed(m, pcb)])
