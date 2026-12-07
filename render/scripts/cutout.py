import sys, glob, os
from PIL import Image, ImageFilter
import numpy as np
from scipy.ndimage import binary_fill_holes, binary_erosion
from rembg import remove, new_session
src, dst = sys.argv[1], sys.argv[2]
os.makedirs(dst, exist_ok=True)
s = new_session('u2net')
for f in sorted(glob.glob(src+'/*.jpg')):
    out = os.path.join(dst, os.path.basename(f).rsplit('.',1)[0]+'.png')
    if os.path.exists(out): continue
    im = Image.open(f).convert('RGB')
    big = im.resize((im.width*2, im.height*2), Image.LANCZOS)
    a = np.array(remove(big, session=s, only_mask=True))
    m = a > 128
    filled = binary_fill_holes(m)
    a2 = np.where(filled & ~m, 255, a).astype(np.uint8)
    am = Image.fromarray(a2).filter(ImageFilter.GaussianBlur(0.8))
    rgba = big.convert('RGBA'); rgba.putalpha(am)
    bb = rgba.getbbox()
    rgba.crop(bb).save(out)
    print(out, rgba.crop(bb).size, flush=True)
