import numpy

DETECT_THRESHOLD_DIFF = 64
DETECT_THRESHOLD_HIGH = 128

NONE_0 = 0
RED_1 = 1
GREEN_2 = 2
BLUE_3 = 3
YELLOW_4 = 4
MAGENTA_5 = 5
CYAN_6 = 6
MAX_COLOR = CYAN_6


class ColorResult:
    def __init__(self, color_id: int, pixel_count: int, midpoint: int):
        self.color_id = color_id
        self.pixel_count = pixel_count
        self.midpoint = midpoint

    def __str__(self):
        return f"[id={self.color_id} n={self.pixel_count} mid={self.midpoint}"


def get_color_primary(b, g, r) -> int:
    """
    Gets the color of a pixel from among the constants:
        RED     = 1
        GREEN   = 2
        BLUE    = 3

    The color is estimated using  a threshold of differences between RGB
    channels rather than a conversion to HSV.

    Args:
        b (numpy.uint8): Blue color channel.
        g (numpy.uint8): Green color channel.
        r (numpy.uint8): Red color channel.

    Returns:
        int: Color ID of the pixel, or 0 if no dominant
        primary or secondary color is measured.
    """
    if (
        r > DETECT_THRESHOLD_HIGH
        and r > g
        and r > b
        and r - g > DETECT_THRESHOLD_DIFF
        and r - b > DETECT_THRESHOLD_DIFF
    ):
        return RED_1
    if (
        g > DETECT_THRESHOLD_HIGH
        and g > r
        and g > b
        and g - r > DETECT_THRESHOLD_DIFF
        and g - b > DETECT_THRESHOLD_DIFF
    ):
        return GREEN_2
    if (
        b > DETECT_THRESHOLD_HIGH
        and b > r
        and b > g
        and b - r > DETECT_THRESHOLD_DIFF
        and b - g > DETECT_THRESHOLD_DIFF
    ):
        return BLUE_3
    return NONE_0


def get_color_secondary(b, g, r) -> int:
    """
    Gets the color of a pixel from among the constants:
        RED     = 1
        GREEN   = 2
        BLUE    = 3
        YELLOW  = 4
        MAGENTA = 5
        CYAN    = 6

    The color is estimated using  a threshold of differences between RGB
    channels rather than a conversion to HSV.

    Args:
        b (numpy.uint8): Blue color channel.
        g (numpy.uint8): Green color channel.
        r (numpy.uint8): Red color channel.

    Returns:
        int: Color ID of the pixel, or 0 if no dominant
        primary or secondary color is measured.
    """
    half_r = r >> 1
    half_g = g >> 1
    half_b = b >> 1
    diff = r - g
    if diff < 25 or diff > 230:
        avg = half_r + half_g
        if avg > b:
            return (
                avg > DETECT_THRESHOLD_HIGH
                and avg - b > DETECT_THRESHOLD_DIFF
                and YELLOW_4
                or NONE_0
            )
        else:
            return (
                b > DETECT_THRESHOLD_HIGH
                and b - avg > DETECT_THRESHOLD_DIFF
                and BLUE_3
                or NONE_0
            )
    diff = r - b
    if diff < 25 or diff > 230:
        avg = half_r + half_b
        if avg > g:
            return (
                avg > DETECT_THRESHOLD_HIGH
                and avg - g > DETECT_THRESHOLD_DIFF
                and MAGENTA_5
                or NONE_0
            )
        else:
            return (
                g > DETECT_THRESHOLD_HIGH
                and g - avg > DETECT_THRESHOLD_DIFF
                and GREEN_2
                or NONE_0
            )
    diff = g - b
    if diff < 25 or diff > 230:
        avg = half_g + half_b
        if avg > r:
            return (
                avg > DETECT_THRESHOLD_HIGH
                and avg - r > DETECT_THRESHOLD_DIFF
                and CYAN_6
                or NONE_0
            )
        else:
            return (
                r > DETECT_THRESHOLD_HIGH
                and r - avg > DETECT_THRESHOLD_DIFF
                and RED_1
                or NONE_0
            )
    return NONE_0


def count_colors(img: numpy.ndarray, include_secondary: bool = False) -> ColorResult:
    """
    Counts the colors present in an image. Every 20 pixels (with an offset of
    10) are sampled to estimate color blob locations. The outside samples of a
    contiguous row is extended to find the edges of the blob, then the midpoint
    of the row is expanded vertically to estimate the blob's size as a
    rectangle.

    Args:
        img (numpy.ndarray(480,640,3)): Image capture from bot's camera.

    Returns:
        ColorResult: The ID, count, and midpoint of the most common color in
        the image.
    """
    color_func = include_secondary and get_color_secondary or get_color_primary
    totals = numpy.zeros(8, numpy.uint32)
    mids = numpy.zeros(8, numpy.uint32)
    r = 10
    while r < 480:
        c = 10
        while c < 640:
            rgb = img[r][c]

            color = color_func(rgb[0], rgb[1], rgb[2])
            if not color:
                c += 20
                continue

            c1 = c - 10
            for o in range(1, 11):
                rgb = img[r][c - o]
                if color != color_func(rgb[0], rgb[1], rgb[2]):
                    c2 = c - o + 1

            c += 20
            next_color = color
            while c < 640 and color == next_color:
                rgb = img[r][c]
                next_color = color_func(rgb[0], rgb[1], rgb[2])
                c += 20
            c -= 20

            c2 = c + 10
            for o in range(1, 10):
                rgb = img[r][c + o]
                if color != color_func(rgb[0], rgb[1], rgb[2]):
                    c2 = c + o - 1

            row_mid = (c1 + c2) >> 1

            r1 = r - 10
            for o in range(1, 11):
                rgb = img[r - o][row_mid]
                if color != color_func(rgb[0], rgb[1], rgb[2]):
                    r1 = r - o + 1

            r2 = r + 10
            for o in range(1, 10):
                rgb = img[r + o][row_mid]
                if color != color_func(rgb[0], rgb[1], rgb[2]):
                    r2 = r + o - 1

            row_total = (c2 - c1) * (r2 - r1) + 1
            color_total = totals[color]
            row_frac = row_total / (color_total + row_total)
            all_frac = color_total / (color_total + row_total)

            mids[color] = mids[color] * all_frac + row_mid * row_frac
            totals[color] += row_total
            c += 20
        r += 20
    highest_color = int(numpy.argmax(totals))
    highest_total = int(totals[highest_color])
    highest_mid = int(mids[highest_color])
    return ColorResult(highest_color, highest_total, highest_mid)
