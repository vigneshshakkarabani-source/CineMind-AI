"""Local contact sheets for checking the exports."""
from pathlib import Path
from PIL import Image
import pymupdf as pdf
import sys
for name in sys.argv[1:]:
    path = Path(name)
    base = Path('artifacts')
    if path.is_dir():
        frames = (Image.open(p) for p in sorted(path.glob('*.png')))
        total=len(list(path.glob('*.png')))
        w,h,n=305,210,4
    else:
        doc=pdf.open(path)
        print(path,len(doc))
        def render(p):
            pix=p.get_pixmap(matrix=pdf.Matrix(.65,.65))
            return Image.frombytes('RGB',(pix.width,pix.height),pix.samples)
        frames=map(render,doc)
        total=len(doc)
        w,h,n=(465,265,2) if total==7 else (166,235,6)
    sheet=Image.new('RGB',(n*w,((total+n-1)//n)*h),'#aaaab0')
    for i,im in enumerate(frames):
        im.thumbnail((w-3,h-3))
        sheet.paste(im,(i%n*w,i//n*h))
    sheet.save(base/(path.stem+'.jpg'),quality=90)

