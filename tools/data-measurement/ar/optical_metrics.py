"""Local rotation-only floor overlap and estimated rotational smear from AR Pet."""
from bisect import bisect_left
import math

MS = 1_000_000


def finite(x):
    return isinstance(x, (int,float)) and math.isfinite(x)


def overlap(previous, current):
    """Fraction des rayons vers le sol qui restent cadrés par rotation seule."""
    if previous is None or current is None:
        return None
    a, fx, fy = previous
    b, bx, by = current
    n = visible = 0
    for i in range(-3, 4):
        for j in range(-3, 4):
            u, v = i*.28/fx, j*.28/fy
            x, y, z = (a[k]*u+a[k+1]*v-a[k+2] for k in (0, 4, 8))
            if y > -.36:
                continue
            n += 1
            right, up, back = (b[k]*x+b[4+k]*y+b[8+k]*z for k in range(3))
            if abs(right*bx) < -back and abs(up*by) < -back:
                visible += 1
    return visible/n if n else 0


def calculate(camera, rotation, stamps, middle, ty, *, image_height_px=2176):
    """Approximation indépendante en interpolant l’axe optique unitaire."""
    if type(image_height_px) is not int or image_height_px <= 0:
        raise ValueError("Image height must be a positive integer")
    if camera is None or not finite(ty) or not .01 < ty < 10:
        return None
    exposure = camera[0]
    if not finite(exposure) or not MS <= exposure <= 150*MS:
        return None

    def axis(t):
        k = bisect_left(stamps, t)
        if k < len(stamps) and stamps[k] == t:
            return rotation[t]
        if k == 0 or k == len(stamps):
            return None
        a, b = stamps[k-1], stamps[k]
        if max(t-a, b-t) > 80*MS:
            return None
        f = (t-a)/(b-a)
        r = [x*(1-f)+y*f for x, y in zip(rotation[a], rotation[b])]
        n = math.hypot(*r)
        return [v/n for v in r] if n > .8 else None

    before, after = axis(middle-16*MS), axis(middle+16*MS)
    if before and after:
        return math.dist(before, after)*(image_height_px/2)*exposure/(32*MS*ty)

