from cad.eng_drawing import Sheet, eng_drawing
from lotion_bottle import (lotion_bottle, BODY_D, BODY_H, NECK_D, NECK_H,
                           STEM_D, STEM_H, HEAD_D, TOTAL_H)

Z1 = BODY_H; Z2 = Z1 + NECK_H; Z3 = Z2 + STEM_H


@eng_drawing(out="lotion_bottle_drawing.pdf")
def lotion_bottle_drawing():
    part = lotion_bottle()
    sheet = Sheet("A3", scale=1.0, title="LOTION PUMP BOTTLE 400ml",
                  part_number="LB-400", material="TBD (CHECK)", revision="A",
                  notes=["CAPACITY 400 ml, CONTENT: LOTION.",
                         "UNSPECIFIED EDGE RADII R1.",
                         "PUMP HEAD HEIGHT 10 = 200 - 140 - 30 - 20 (DERIVED).",
                         "NOZZLE, THREAD SPEC, WALL THICKNESS: TO BE CONFIRMED."])
    front = sheet.view(part, "front", at=(175, 168))
    top = sheet.view(part, "top", at=(320, 200))
    iso = sheet.view(part, "iso", at=(320, 110), scale=0.5, label="ISO (1:2)")
    # 높이 (왼쪽)
    front.dim((-BODY_D/2, 0, 0), (-BODY_D/2, 0, TOTAL_H), offset=-28, orientation="v")
    front.dim((-BODY_D/2, 0, 0), (-BODY_D/2, 0, BODY_H), offset=-14, orientation="v")
    # 높이 (오른쪽, 목/기둥/헤드)
    front.dim((NECK_D/2, 0, Z1), (NECK_D/2, 0, Z2), offset=30, orientation="v")
    front.dim((STEM_D/2, 0, Z2), (STEM_D/2, 0, Z3), offset=35, orientation="v")
    front.dim((HEAD_D/2, 0, Z3), (HEAD_D/2, 0, TOTAL_H), offset=25, orientation="v")
    # 지름
    front.dim((-BODY_D/2, 0, 0), (BODY_D/2, 0, 0), offset=-12, text="⌀<>", orientation="h")
    front.dim((-NECK_D/2, 0, Z1+15), (NECK_D/2, 0, Z1+15), offset=-25, text="⌀<>", orientation="h")
    front.dim((-STEM_D/2, 0, Z2+10), (STEM_D/2, 0, Z2+10), offset=-20, text="⌀<>", orientation="h")
    front.dim((-HEAD_D/2, 0, TOTAL_H), (HEAD_D/2, 0, TOTAL_H), offset=10, text="⌀<>", orientation="h")
    front.note("R1 (TYP.)", (BODY_D/2, 0, 0), offset=(15, -8))
    return sheet


if __name__ == "__main__":
    lotion_bottle_drawing()
