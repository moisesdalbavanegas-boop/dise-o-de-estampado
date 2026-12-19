"""
Vista con LUPA: dibuja un archivo de bordado (DST/PES) ampliado y con el grosor real del hilo,
para encontrar huecos entre piezas o entre filas ANTES de bordar.
Uso:  python herramientas/vista_lupa.py archivo.dst salida.png [px_por_mm=30] [grosor_hilo_mm=0.42]
Si en la lupa se ven zonas negras dentro de una figura = huecos reales: subir densidad o traslapar.
"""
import sys, pyembroidery as pe
from PIL import Image, ImageDraw
pat=pe.read(sys.argv[1]); S=float(sys.argv[3]) if len(sys.argv)>3 else 12  # px por mm
x1,y1,x2,y2=pat.bounds()
W,H=int((x2-x1)/10*S)+20,int((y2-y1)/10*S)+20
im=Image.new("RGB",(W,H),"black"); d=ImageDraw.Draw(im)
cols=[t.hex_color() for t in pat.threadlist] or ["#bbbbbb"]; ci=0; prev=None
for x,y,c in pat.stitches:
    X,Y=(x-x1)/10*S+10,(y-y1)/10*S+10
    if c==pe.STITCH:
        if prev: d.line([prev,(X,Y)],fill=cols[ci%len(cols)],width=max(1,int(float(sys.argv[4])*S) if len(sys.argv)>4 else int(0.45*S)))
        prev=(X,Y)
    elif c==pe.COLOR_CHANGE: ci+=1; prev=None
    else: prev=None if c!=pe.JUMP else None
im.save(sys.argv[2])
