"""공급대 작업용 MC 환봉 (손그림 기준: Ø50 x 1000)"""
from build123d import Cylinder, Rot

D, L = 50, 1000   # 지름, 길이 (mm)


def mc_bar():
    # 길이 방향을 X축으로 눕힘, 왼쪽 끝 x=0
    return Rot(0, 90, 0) * Cylinder(D / 2, L).translate((0, 0, 0))
