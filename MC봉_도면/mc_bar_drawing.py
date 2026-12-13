from cad.eng_drawing import Sheet, eng_drawing
from mc_bar import mc_bar, D, L


@eng_drawing(out="mc_bar_drawing.pdf")
def mc_bar_drawing():
    part = mc_bar()
    sheet = Sheet("A4", scale=0.2, title="MC ROUND BAR (FEEDER WORK USE)",
                  part_number="70508292", material="MC NYLON (MC)", revision="A",
                  notes=["SIZE: Ø50 x 1000 (mm).",
                         "TOLERANCE, CHAMFER, SURFACE FINISH: TO BE CONFIRMED."])
    front = sheet.view(part, "front", at=(135, 135))
    end = sheet.view(part, "right", at=(260, 135))
    front.dim((-L/2, 0, D/2), (L/2, 0, D/2), offset=15, orientation="h")
    front.dim((-L/2, 0, -D/2), (-L/2, 0, D/2), offset=-15, orientation="v", text="⌀<>")
    return sheet


if __name__ == "__main__":
    mc_bar_drawing()
