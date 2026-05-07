import time

def is_yellow(b, g, r):
    diff = r - g
    return (diff < 25 or diff > 230) and r > b and g > b and (r >> 1) + (g >> 1) - b > 70

def is_red(b, g, r):
    diff = g - b
    return (diff < 25 or diff > 230) and r > b and r > g and r - (b >> 1) - (g >> 1) > 70

def is_green(b, g, r):
    diff = r - b
    return (diff < 25 or diff > 230) and g > r and g > b and g - (r >> 1) - (b >> 1) > 70

def is_blue(b, g, r):
    diff = r - g
    return (diff < 25 or diff > 230) and b > r and b > g and b - (r >> 1) - (g >> 1) > 70

def count(img, r, c, color_test):
    total = 0
    mid = 0
    r = 10
    while r < 480:
        c = 10
        while c < 640:
            rgb = img[r][c]
            if not color_test(rgb[0], rgb[1], rgb[2]):
                c += 20
                continue
            c1 = c - 10
            for o in range(1, 11):
                rgb = img[r][c - o]
                if not color_test(rgb[0], rgb[1], rgb[2]):
                    c2 = c - o + 1
            while c < 640 and color_test(rgb[0], rgb[1], rgb[2]):
                c += 20
                rgb = img[r][c]
            c -= 20
            c2 = c + 10
            for o in range(1, 11):
                rgb = img[r][c + o]
                if not color_test(rgb[0], rgb[1], rgb[2]):
                    c2 = c + o - 1
            c += 20
            row_mid = (c1 + c2) >> 1
            r1 = r - 10
            for o in range(1, 11):
                rgb = img[r - o][row_mid]
                if not color_test(rgb[0], rgb[1], rgb[2]):
                    r1 = r - o + 1
            r2 = r + 10
            for o in range(1, 11):
                rtb = img[r + o][row_mid]
                if not color_test(rgb[0], rgb[1], rgb[2]):
                    r2 = r + o - 1
            row_total = (c2 - c1) * (r2 - r1) + 1
            row_frac = row_total / (total + row_total)
            all_frac = total / (total + row_total)
            mid = mid * all_frac + row_mid * row_frac
            total += row_total
        r += 20
    return total

def process(img):
    total = 0
    for r in range(10, 480, 20):
        for c in range(10, 640, 20):
            rgb = img[r][c]
            if not is_yellow(rgb[0], rgb[1], rgb[2]):
                continue
            total += count(img, r, c, is_yellow)



start = time.time()
process(img)
end = time.time()
print(format(end - start, '.6'))
