"""Image-backed glass surfaces; controls retain their native callbacks."""
from PIL import Image, ImageFilter, ImageDraw

SURFACE = '#e5eff1'
INK = '#143548'

def glass_image(image, box, radius=22, opacity=185):
    patch = image.crop(box).convert('RGBA').filter(ImageFilter.GaussianBlur(15))
    patch = Image.alpha_composite(patch, Image.new('RGBA', patch.size, (235,247,249,opacity)))
    mask = Image.new('L', patch.size)
    ImageDraw.Draw(mask).rounded_rectangle((0,0,patch.width-1,patch.height-1),radius=radius,fill=255)
    patch.putalpha(mask)
    return patch
