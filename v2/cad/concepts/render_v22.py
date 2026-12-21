"""Render the actual pod sections, with electronics envelopes and display screws."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import to_rgb
from matplotlib.patches import Patch

from export_print_v21 import render_scene
from prototype_v22 import (OUT, P, SRC, button, components, cut_seats, fastener,
                           flare, mount, solid)

INK, FRAME, BOARD, PLUG, DISC, METAL = "#142639", "#526884", "#26bc87", "#efd9a7", "#ff8c32", "#d5dfed"


def render(front, disc, boards):
    fig = plt.figure(figsize=(13, 8), dpi=150)
    fig.text(.046, .927, "Sonar   /   v2.2     •     Pod retention", color=INK, size=22, weight="bold")
    fig.text(.047, .883, "Two removable buttons stop each board from sliding toward the cheek.", color=INK, size=13)
    # The recess in this illustration indicates the driver side only.
    drive = P.box(-1.1, 1.1, -.24, .24, 1.2, 2) + P.box(-.24, .24, -1.1, 1.1, 1.2, 2)
    screw = fastener() - drive
    recess = drive ^ P.box(-2, 2, -2, 2, 1.2, 1.48)
    boards = boards.copy()
    for x in (-7.5, 7.5):
        port = P.cyl("z", -21, P.MIC["board"] + .8, .25, x, P.BYC + 1.95)
        boards["board_mic"] -= port.transform(P.pod_tf(1))
    for side, name, rect, view, title in [
        (1, "mic", [.035, .475, .93, .34], [.12, 1, .25], "01    Microphones   /   cheek side"),
        (1, "mic", [.035, .135, .45, .23], [.025, .36, -1], "02    Microphones   /   underside"),
        (-1, "speaker", [.515, .135, .45, .23], [-.17, 1, -.45], "03    Speakers   /   cheek side and underside")
    ]:
        tf = P.pod_tf(side)
        inv = np.linalg.inv(np.vstack([tf, [0, 0, 0, 1]]))[:3]
        cut = P.box(-16.35, 16.35, -7, 9, -25, -12.5)
        meshes = []

        def add(obj, color):
            mesh = P.to_tm(obj.transform(inv) ^ cut)
            meshes.append((mesh, np.zeros(len(mesh.faces), int), to_rgb(color)))

        add(front, FRAME)
        add(boards["board_" + name], BOARD)
        add(boards["plug_" + name], PLUG)
        for end in (-1, 1):
            add(mount(disc, side, end), DISC)
            add(mount(screw, side, end), METAL)
            add(mount(recess, side, end), INK)
        ax = fig.add_axes(rect)
        render_scene(ax, meshes, view, round(rect[2] * 1950), round(rect[3] * 1200))
        fig.text(rect[0] + .012, rect[1] + rect[3] + .012, title, size=12, weight="bold", color=INK)
    fig.text(.047, .102, "Both openings widen toward the front (bottom of view).", size=10.5, color=INK)
    fig.text(.527, .102, "The connector and both speaker faces stay clear.", size=10.5, color=INK)
    labels = [(DISC, "Printed button"), (METAL, "M2 × 5 screw"), (BOARD, "PCB and components"),
              (PLUG, "Connector and wire envelope"), (FRAME, "Frame section")]
    fig.legend(handles=[Patch(facecolor=c, label=t) for c, t in labels], ncol=5, frameon=False,
               loc="lower center", bbox_to_anchor=(.5, .018), labelcolor=INK, fontsize=10, handlelength=1.15)
    fig.savefig(OUT / "assembly.png")
    plt.close(fig)


if __name__ == "__main__":
    render(flare(cut_seats(solid(SRC / "front.stl"))), button(), components())
