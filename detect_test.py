import color_test
import numpy
import sys
import cv2
import time


def count_colors(img: numpy.ndarray):
    color_func = color_test.get_color_primary
    totals = numpy.zeros(4, numpy.uint32)
    mids = numpy.zeros(4, numpy.uint32)

    for r in range(0, 48):
        for c in range(0, 64):
            bgr = img[r][c]
            color = color_func(bgr[0], bgr[1], bgr[2])
            if color != 0:
                totals[color] += 1
                mids[color] += c

    highest_color = numpy.argmax(totals)
    # highest_total = int(totals[highest_color])
    # highest_mid = int(mids[highest_color])
    return highest_color, totals, mids


def main(args):
    cam = cv2.VideoCapture(0)
    cam.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
    cam.set(cv2.CAP_PROP_EXPOSURE, -156)

    while True:
        img_err, img = cam.read()

        a = time.monotonic()
        small = cv2.resize(img, (64, 48))
        high, totals, mids = count_colors(small)
        b = time.monotonic()
        if (high != 0):
            print(high, list(totals), mids[high] / totals[high] * 10, format(b-a, '.3f'))

        # cv2.putText(
        #     img,
        #     f"Color {context.color_result.color_id} {context.color_result.pixel_count}, {context.color_result.midpoint}",
        #     (10, 30),
        #     cv2.FONT_HERSHEY_SIMPLEX,
        #     1,
        #     (0, 0, 0),
        #     2,
        # )
        # cv2.imshow("frame", img)
        # if cv2.waitKey(1) & 0xFF == ord("q"):
        #     break


if __name__ == "__main__":
    sys.exit(main(sys.argv))
