#!/usr/bin/env python3
"""Generate the WeaponFX Spirit Sacred Primitive Atlas (64x64 cells)."""
from PIL import Image, ImageDraw
import math, json, argparse
CELL=64

def tile(kind):
    s=4
    im=Image.new("RGBA",(CELL*s,CELL*s),(0,0,0,0)); d=ImageDraw.Draw(im)
    def poly(points,color): d.polygon([(round(x*s),round(y*s)) for x,y in points],fill=color)
    def ellipse(box,color): d.ellipse(tuple(round(v*s) for v in box),fill=color)
    if kind=="mote":
        poly([(8,49),(17,37),(29,23),(42,12),(50,8),(47,19),(37,31),(25,43),(13,54)],(202,145,45,210))
        poly([(12,47),(21,36),(31,25),(42,17),(45,15),(41,24),(31,34),(21,44),(15,50)],(255,221,139,235))
        poly([(18,42),(27,32),(36,23),(42,19),(38,27),(29,36),(22,43)],(255,248,221,250))
        ellipse((37,15,49,27),(255,255,242,255)); ellipse((40,17,46,23),(255,255,255,255))
        ellipse((8,52,12,56),(255,205,94,180)); ellipse((17,51,20,54),(255,242,200,190))
    elif kind=="wisp":
        poly([(8,47),(12,37),(20,28),(30,22),(40,20),(49,24),(54,31),(49,28),(42,25),(33,27),(24,33),(18,41),(14,51)],(190,129,35,205))
        poly([(13,46),(17,38),(24,32),(32,28),(40,28),(46,31),(41,31),(34,31),(27,36),(21,43),(17,50)],(255,222,145,230))
        poly([(18,43),(24,36),(31,32),(38,31),(33,35),(27,39),(22,46)],(255,250,226,250))
        ellipse((44,22,50,28),(255,246,209,220)); ellipse((9,48,13,52),(255,203,99,180))
    elif kind=="star":
        poly([(32,4),(38,25),(60,32),(38,38),(32,60),(26,38),(4,32),(26,26)],(207,151,49,220))
        poly([(32,10),(36,27),(54,32),(36,36),(32,54),(28,36),(10,32),(28,28)],(255,226,155,245))
        poly([(32,17),(35,29),(47,32),(35,35),(32,47),(29,35),(17,32),(29,29)],(255,251,232,255))
        ellipse((28,28,36,36),(255,255,255,255))
    elif kind=="burst":
        rays=[(32,3,36,24),(32,61,28,40),(3,32,24,28),(61,32,40,36),(11,11,26,26),(53,53,38,38),(53,11,38,26),(11,53,26,38)]
        for x1,y1,x2,y2 in rays:
            dx=x2-x1; dy=y2-y1; length=math.hypot(dx,dy); nx=-dy/length*2.2; ny=dx/length*2.2
            poly([(x1,y1),(x2+nx,y2+ny),(x2-nx,y2-ny)],(208,151,52,215))
        ellipse((23,23,41,41),(255,222,145,245)); ellipse((27,27,37,37),(255,255,246,255))
    return im.resize((CELL,CELL),Image.Resampling.NEAREST)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output",default="spirit_sacred_primitives_64x64.png")
    p.add_argument("--manifest",default="spirit_sacred_primitives_manifest.json")
    a=p.parse_args(); kinds=["mote","wisp","star","burst"]
    atlas=Image.new("RGBA",(CELL*4,CELL),(0,0,0,0))
    for i,k in enumerate(kinds): atlas.alpha_composite(tile(k),(i*CELL,0))
    atlas.save(a.output)
    m={"atlas":a.output,"size":[256,64],"format":"RGBA","filter":"Nearest",
       "regions":[{"id":i,"kind":k,"x":i*CELL,"y":0,"width":CELL,"height":CELL} for i,k in enumerate(kinds)]}
    with open(a.manifest,"w",encoding="utf-8") as f: json.dump(m,f,ensure_ascii=False,indent=2)
if __name__=="__main__": main()
