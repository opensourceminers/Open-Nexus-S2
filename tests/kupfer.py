"""S2 R1. Read KiCad 10's saved polygon fills. Descriptive checks only, no field solver."""
from collections import Counter
import math
from pathlib import Path
import re

layout = (Path(__file__).resolve().parents[1]/"hardware/Open-Nexus-S2.kicad_pcb").read_text(encoding="utf-8")
def blocks(data, name, level=1):
    indent = "\t"*level
    return re.findall(r"^"+indent+r"\("+name+r"\b.*?^"+indent+r"\)$",data,re.M|re.S)
def field(data, name):
    return re.search(r"\("+name+r' ([^)]*)\)',data)[1].strip('"')
def nums(data, name):
    return tuple(map(float,field(data,name).split()))
def need(value, message):
    if not value:
        raise SystemExit(message)
pads, vias, refs = [], [], set()
for part in blocks(layout,"footprint"):
    x,y,*a = nums(part,"at")
    a = -math.radians((a or [0])[0])
    side=field(part,"layer")
    ref = re.search(r'\(property "Reference" "([^"]+)"',part)[1]
    refs.add(ref)
    need(("("+ "layer " + '"' + side[0] + '.CrtYd"') in part, ref+" Courtyard")
    for pad in blocks(part,"pad",2):
        i,j,*angle = nums(pad,"at")
        w,h = nums(pad,"size")
        if (angle or [0])[0]%180 == 90:
            w,h=h,w
        px,py = x+i*math.cos(a)-j*math.sin(a),y+i*math.sin(a)+j*math.cos(a)
        n = re.search(r'\(pad "([^"]*)"',pad)[1]
        net = field(pad,"net") if '(net "' in pad else '-'
        pads.append((ref,n,net,px,py,w,h,"*" if "thru_hole" in pad else side))
need(len(refs)==219, "Unexpected S2 R1 component count")
for via in blocks(layout,"via"):
    vias.append((field(via,"net"),*nums(via,"at"),nums(via,"drill")[0]))
need(len(vias)==570, "Unexpected S2 R1 via count")
asic=Counter(p[1] for p in pads if p[0]=="U21")
need((sum(asic.values()),asic["31"],asic["32"])==(93,34,29),"U21 pad map")
asic=Counter(p[1] for p in pads if p[0]=="U6")
need((sum(asic.values()),asic["31"],asic["32"])==(93,34,29),"U6 pad map")
print("U6: 93 Pads, 34 CORE, 29 MID im Innenfeld")
vp=Counter()
for ref,n,net,x,y,w,h,side in pads:
    if side=="*":
        continue
    for v,i,j,_ in vias:
        if v==net and abs(i-x)<w/2 and abs(j-y)<h/2:
            vp[ref]+=1
print("U21: 93 Pads, 34 MID, 29 GND im Innenfeld")
print("Via-Mitten innerhalb gleichnamiger SMD-Padrechtecke:",sum(vp.values()),"Treffer, U21:",vp["U21"],"U6:",vp["U6"])
print("Weitere Bauteile:",", ".join(sorted(set(vp)-{"U21","U6"})))
for group in [("C69","C70","C75","C76"),("C79","C80","C81","C82"),("C94","C95","C98","C99"),("C90","C91","C92","C93")]:
    gaps=[]
    for a,b in zip(group,group[1:]):
        p,q=[next(p for p in pads if p[:2]==pair) for pair in [(a,"2"),(b,"1")]]
        need(p[2]==q[2] and p[3]==q[3], "Tap net")
        gaps.append(p[4]-q[4]-(p[6]+q[6])/2)
    need(min(gaps)>.28, "Tap spacing")
    print("/".join(group), "kleinster Padabstand %.3f mm" % min(gaps))
fills=[]
for zone in blocks(layout,"zone"):
    name=field(zone,"net")
    if name not in ("CORE","GND"):
        continue
    for poly in blocks(zone,"filled_polygon",2):
        points=[(float(x),float(y)) for x,y in re.findall(r"\(xy ([\d.]+) ([\d.]+)\)",poly)]
        need(len(points)>2, "Unfilled polygon")
        fills.append((name,field(poly,"layer"),list(zip(points,points[1:]+points[:1]))))
def width_at(name,z):
    # Even-odd scanline intersection with each filled polygon.
    y=z+20
    width=Counter()
    for net,layer,edges in fills:
        if net != name: continue
        xs=sorted(a+(y-b)*(c-a)/(d-b) for (a,b),(c,d) in edges if (b>y)!=(d>y))
        need(len(xs)%2==0, "Odd crossing count")
        width[layer]+=sum(v-u for u,v in zip(xs[::2],xs[1::2]))
    return width
for net in ("CORE","GND"):
    ys=[(i+.5)*.25+65 for i in range(168)]
    widths=[sum(width_at(net,y).values()) for y in ys]
    need(min(widths)>0, "Missing section")
    at=ys[widths.index(min(widths))]
    s=" ".join("%s=%.2f"%(l,x) for l,x in sorted(width_at(net,at).items()) if x>0)
    print("%s: kleinste summierte Flächenbreite %.2f mm bei Y %.3f mm" % (net,min(widths),at),s)
print("Nur Flächen im mittleren Abschnitt.")
