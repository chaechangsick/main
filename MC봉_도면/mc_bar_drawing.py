from cad.eng_drawing import Sheet, eng_drawing
from mc_bar import mc_bar, D, L


@eng_drawing(out="mc_bar_drawing.pdf")
def mc_bar_drawing():
    part = mc_bar()
    sheet = Sheet("A3", scale=0.25, title="MC ROUND BAR (FEEDER WORK USE)",
                  part_number="70508292", material="MC NYLON (MC)", revision="A",
                  notes=["SIZE: Ø50 x 1000 (mm).",
                         "TOLERANCE, CHAMFER, SURFACE FINISH: TO BE CONFIRMED."])
    front = sheet.view(part, "front", at=(185, 190))
    end = sheet.view(part, "right", at=(355, 190))
    front.dim((-L/2, 0, D/2), (L/2, 0, D/2), offset=15, orientation="h")
    front.dim((-L/2, 0, -D/2), (-L/2, 0, D/2), offset=-15, orientation="v", text="⌀<>")
    end.diameter((0, 0, 0), D/2, angle=45)
    return sheet


if __name__ == "__main__":
    mc_bar_drawing()
