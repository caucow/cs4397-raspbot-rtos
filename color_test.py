import numpy

RED = 1
GREEN = 2
BLUE = 3
YELLOW = 4
MAGENTA = 5
CYAN = 6


def get_color(b, g, r):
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
        int or False: Color ID of the pixel, or False if no dominant primary
        or secondary color is measured.
    """
    half_r = r >> 1
    half_g = g >> 1
    half_b = b >> 1
    diff = r - g
    if diff < 25 or diff > 230:
        avg = half_r + half_g
        if avg > b:
            return avg - b > 70 and YELLOW
        else:
            return b - avg > 70 and BLUE
    diff = r - b
    if diff < 25 or diff > 230:
        avg = half_r + half_b
        if avg > g:
            return avg - g > 70 and MAGENTA
        else:
            return g - avg > 70 and GREEN
    diff = g - b
    if diff < 25 or diff > 230:
        avg = half_g + half_b
        if avg > r:
            return avg - r > 70 and CYAN
        else:
            return r - avg > 70 and RED
    return False


def count(img):
    """
    Counts the colors present in an image. Every 20 pixels (with an offset of
    10) are sampled to estimate color blob locations. The outside samples of a
    contiguous row is extended to find the edges of the blob, then the midpoint
    of the row is expanded vertically to estimate the blob's size as a
    rectangle.

    Args:
        img (numpy.ndarray(480,640,3)): Image capture from bot's camera.

    Returns:
        int: ID of the most common color in the image.
        int: Estimated total pixels of the common color.
        int: Estimated average horizontal midpoint of the common color.
    """
    totals = numpy.zeros(8, numpy.uint32)
    mids = numpy.zeros(8, numpy.uint32)
    r = 10
    while r < 480:
        c = 10
        while c < 640:
            rgb = img[r][c]

            color = get_color(rgb[0], rgb[1], rgb[2])
            if not color:
                c += 20
                continue

            c1 = c - 10
            for o in range(1, 11):
                rgb = img[r][c - o]
                if color != get_color(rgb[0], rgb[1], rgb[2]):
                    c2 = c - o + 1

            c += 20
            rgb = img[r][c]
            while c < 640 and color == get_color(rgb[0], rgb[1], rgb[2]):
                c += 20
                rgb = img[r][c]
            c -= 20

            c2 = c + 10
            for o in range(1, 11):
                rgb = img[r][c + o]
                if color != get_color(rgb[0], rgb[1], rgb[2]):
                    c2 = c + o - 1

            row_mid = (c1 + c2) >> 1

            r1 = r - 10
            for o in range(1, 11):
                rgb = img[r - o][row_mid]
                if color != get_color(rgb[0], rgb[1], rgb[2]):
                    r1 = r - o + 1

            r2 = r + 10
            for o in range(1, 11):
                rgb = img[r + o][row_mid]
                if color != get_color(rgb[0], rgb[1], rgb[2]):
                    r2 = r + o - 1

            row_total = (c2 - c1) * (r2 - r1) + 1
            color_total = totals[color]
            row_frac = row_total / (color_total + row_total)
            all_frac = color_total / (color_total + row_total)

            mids[color] = mids[color] * all_frac + row_mid * row_frac
            totals[color] += row_total
            c += 20
        r += 20
    highest_color = numpy.argmax(totals)
    return highest_color, totals[highest_color], mids[highest_color]
