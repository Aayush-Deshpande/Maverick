import pymupdf, sys
d = pymupdf.open("../Survey_Paper_v4.pdf")
for i, p in enumerate(d):
    h = p.rect.height; w = p.rect.width; B = [b[:4] for b in p.get_text("blocks") if b[3] < h - 50] + [tuple(x["bbox"]) for x in p.get_image_info()]
    L = max([b[3] for b in B if b[0] < w / 2 - 10], default=0); R = max([b[3] for b in B if b[2] > w / 2 + 10], default=0); bot = h - 57
    print(i + 1, "empty left %d mm, right %d mm" % ((bot - L) * .3528, (bot - R) * .3528))
