import sys, os
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import label, binary_fill_holes, binary_opening
src, dst, thr = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src).convert('RGB').resize((750,1000), Image.LANCZOS)
a = np.array(im).astype(int)
near = (a.min(axis=2) >= thr)
lab, n = label(near)
edge = set(lab[0,:])|set(lab[-1,:])|set(lab[:,0])|set(lab[:,-1]); edge.discard(0)
bg = np.isin(lab, list(edge))
fg = binary_fill_holes(~bg)
fg = binary_opening(fg, iterations=2)
alpha = Image.fromarray((fg*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
rgba = im.convert('RGBA'); rgba.putalpha(alpha)
rgba.crop(rgba.getbbox()).save(dst)
