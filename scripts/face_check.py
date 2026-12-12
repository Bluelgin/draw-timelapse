"""Create a diagnostic sheet only. Inputs are never modified. Requires Pillow."""
from argparse import ArgumentParser
from PIL import Image, ImageOps, ImageDraw
from pathlib import Path

def crop(im, box, parser):
    x,y,w,h = box
    if min(x,y)<0 or min(w,h)<=0 or x+w>im.width or y+h>im.height:
        parser.error(f"box {box} lies outside {im.size}")
    return ImageOps.contain(im.crop((x,y,x+w,y+h)), (320,320), Image.Resampling.LANCZOS)

def main():
    p=ArgumentParser(description="Compare faces in the same composition. Coordinates use oriented input pixels.")
    p.add_argument("reference")
    p.add_argument("work")
    p.add_argument("output",type=Path)
    p.add_argument("--face", action="append", type=int, nargs="+", required=True,
                   help="reference x y width height, optionally followed by work x y width height")
    a=p.parse_args()
    refs=[]
    for f in (a.reference,a.work):
        with Image.open(f) as im:
            refs.append(ImageOps.exif_transpose(im).convert("RGB"))
    ref,work=refs
    sheet=Image.new("RGB",(1320,345*len(a.face)),"#252430")
    pen=ImageDraw.Draw(sheet)
    for i,b in enumerate(a.face):
        if len(b) not in (4,8):
            p.error("each --face needs 4 or 8 values")
        if len(b)==4:
            sx,sy=work.width/ref.width,work.height/ref.height
            if abs(sx/sy-1)>.01:
                p.error("different aspect ratios: supply both boxes per face")
            x,y,w,h=b
            b=b+[round(x*sx),round(y*sy),round((x+w)*sx)-round(x*sx),round((y+h)*sy)-round(y*sy)]
        left,right=crop(ref,b[:4],p),crop(work,b[4:],p)
        for j,img in enumerate((left,right,ImageOps.grayscale(left),ImageOps.grayscale(right))):
            x,y=330*j,345*i
            pen.text((x+6,y+3),f"{i+1}  "+("Reference","Work","Reference gray","Work gray")[j],fill="white")
            sheet.paste(img,(x+(330-img.width)//2,y+21+(320-img.height)//2))
    with a.output.open("xb") as dst:
        sheet.save(dst,format="PNG")
if __name__=="__main__":
    main()
