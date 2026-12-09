"""로션 펌프 용기 400ml - 외형 모델 (치수: 사용자 제공)"""
from build123d import Cylinder, Align, Pos, fillet, Axis

# 사용자 제공 치수 (mm)
BODY_D, BODY_H = 65, 140      # 몸통
NECK_D, NECK_H = 25, 30       # 목
STEM_D, STEM_H = 10, 20       # 캡(펌프 기둥)
HEAD_D = 30                   # 펌프헤드 지름
TOTAL_H = 200                 # 전체 높이
HEAD_H = TOTAL_H - BODY_H - NECK_H - STEM_H   # = 10 (계산값)
R = 1                          # 모서리 R

A = (Align.CENTER, Align.CENTER, Align.MIN)


def lotion_bottle():
    body = Cylinder(BODY_D / 2, BODY_H, align=A)
    body = fillet(body.edges().filter_by(Axis.Z, reverse=True), R)
    neck = Pos(0, 0, BODY_H) * Cylinder(NECK_D / 2, NECK_H, align=A)
    stem = Pos(0, 0, BODY_H + NECK_H) * Cylinder(STEM_D / 2, STEM_H, align=A)
    head = Pos(0, 0, BODY_H + NECK_H + STEM_H) * Cylinder(HEAD_D / 2, HEAD_H, align=A)
    head = fillet(head.edges().filter_by(Axis.Z, reverse=True), R)
    return body + neck + stem + head
