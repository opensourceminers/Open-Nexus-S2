"""Prüfung der Einbauräume von R1. Maße in mm, Nennwerte.
Python 3.12. Für STEP und den optionalen LILYGO-Abgleich zusätzlich cadquery-ocp-novtk 8.0.1.1.0.
"""
import argparse, csv, hashlib, io, math, re
from itertools import combinations
from pathlib import Path

here=Path(__file__).resolve().parent
a1=here.parent
ap=argparse.ArgumentParser()
ap.add_argument("--step",type=Path,help="STEP-Modell der Vollbestückung schreiben")
ap.add_argument("--modul",type=Path,help="Lokale, unveränderte t-display-s3-full.stp von LILYGO")
ap.add_argument("--write",action="store_true",help="Bauraum.csv aktualisieren")
opt=ap.parse_args()
def check(ok,message):
    if not ok: raise ValueError(message)
def read_pos(name):
    with (a1/'bom'/name).open(encoding='utf-8-sig',newline='') as fp:
        return {r['Ref']:r for r in csv.DictReader(fp)}
pos=read_pos('Positionen-KiCad.csv')
check(len(pos)==219,'Positionen prüfen')
# Koordinaten ab Ecke links oben. Y läuft auf der Zeichnung nach unten. Z ab nominaler Oberfläche.
def loc(ref,x=0,y=0):
    r=pos[ref]
    if r['Side']=='bottom': y=-y
    t=math.radians(float(r['Rot']))
    return (float(r['PosX'])-100+x*math.cos(t)+y*math.sin(t),
            -float(r['PosY'])-20-x*math.sin(t)+y*math.cos(t))
def corners(ref):
    family=pos[ref]['Package']
    f=(a1/'hardware'/'OpenNexusS2.pretty'/(family+'.kicad_mod')).read_text(encoding="utf-8-sig")
    rect=next(line for line in f.splitlines() if '(fp_rect ' in line and '"F.Fab"' in line)
    x,y,u,v=map(float,re.search(r'\(start ([-.0-9]+) ([-.0-9]+)\) \(end ([-.0-9]+) ([-.0-9]+)\)',rect).groups())
    pts=[loc(ref,x,y),loc(ref,u,v)]
    return [min(p[0] for p in pts),min(p[1] for p in pts),max(p[0] for p in pts),max(p[1] for p in pts)]
def region(x,y,w,d):
    return [x-w/2,y-d/2,x+w/2,y+d/2]
heights={'0402':.65,'0603':1.05,'0805':1.5,'1206':1.9,'ARGB':9.2,'BM1373CC':1.8,
    'CaseD':3.1,'SMA':2.4,'Fan4':10,'HR913550A':14,'Keystone3568':20,'L_SLC':7.8,
    'L3x3':1.5,'LQFN40':1.52,'LQFP48':1.6,'MSOP10':1.2,'SMB':2.55,'Sock12':8.51,'SOD123':1.4,
    'SOIC8':1.75,'SOT23':1.2,'SOT235':1.5,'SOT236':1.5,'SOT563':.7,'TSSOP14':1.2,'TSSOP16':1.2,'XO3225':1.2,'XT30':9,'XTAL3225':1.2}
# Hüllkörper für Planung. Keine Herstellerbibliothek. Grenzen unabhängig von der Farbe.
parts={}
def add(ref,xy,lo,hi,kind,colour,source):
    x,y,u,v=xy
    check(x<u and y<v and lo<hi and ref not in parts,ref)
    parts[ref]=(tuple(round(b,5) for b in (x,y,lo,u,v,hi)),kind,colour,source)
for ref,r in pos.items():
    pkg=r['Package']
    col={'Can8':'c0c6cb','Fan4':'faf0d3','XT30':'ffbf23','HR913550A':'b5bfca',
        'Keystone3568':'226747','L_SLC':'626b74','BM1373CC':'242e36',
        'CaseD':'44464d','XO3225':'d5b978','XTAL3225':'dec997'}.get(pkg,'ba9663' if ref.startswith('C') else '343844')
    height=heights.get(pkg)
    basis='Nennwert'
    xy=corners(ref)
    if pkg=='Can8':
        height=10.2 if ref in ('C66','C67') else 11.9
        basis='Panasonic, Nennkörper im Begrenzungsquadrat'
    if pkg=='LQFN40': basis='TI, Nennfläche und obere Gehäusehöhe'
    if pkg=='Fan4':
        # Reibschluss hinter der Stiftreihe als zusätzliche Platzreserve in beide Richtungen prüfen.
        x,y=loc(ref,3.81,0)
        xy=region(x,y,*((10.2,6.6) if ref!='M3' else (6.6,10.2)))
        basis='Molex, Tiefe als symmetrischer Prüfbereich'
    if pkg=='Keystone3568': basis='Nennwert inkl. Sicherung bei Vollbestückung'
    lo,hi=(0,height) if r['Side']=='top' else (-1.6-height,-1.6)
    add(ref,xy,lo,hi,pkg,col,basis)
# Modul-STEP in der Draufsicht. Die 24 Bohrungsachsen legen Winkel und Versatz fest.
x0,y0=loc('J10')
x1,y1=loc('J11')
check(abs(x1-x0)<1e-5 and abs(y1-y0-22.86)<1e-5,"Modulreihen")
ox,oy=x0+51.9434,y0+11.4404
seat=8.51+2.54
def modrect(a,b,c,d):
    return (ox-d,oy+a,ox-b,oy+c)
for row in ('J10','J11'):
    add('Stifte_'+row,corners(row),8.51,seat,'Zwischenlage','292e35','Steckhöhe nominal')
add('Display_PCB',modrect(-12.7525,0,12.7527,60.7822),seat,seat+1.2,'Modul','144d48','LILYGO, vereinfacht')
add('Anzeige',modrect(-12.975,6.6622,12.975,56.5322),seat+1.2,seat+6.38,'Modul','164257','LILYGO, vereinfacht')
add('USB',modrect(-4.6128,-1.2,4.3372,6.3),seat+1.2,seat+4.36,'Modul','b1bcc8','LILYGO, vereinfacht')
add('Modul_unten',modrect(-12.7525,0,13.3376,60.7822),seat-3.5,seat,'Reserve','487674','Prüfbereich ohne Aussparungen für J10 und J11')
# Kühlerbereiche aus Dwgs.User. Unter der Brücke bleiben 3 mm frei für Passivteile.
pcb=(a1/'hardware/Open-Nexus-S2.kicad_pcb').read_text(encoding='utf-8-sig')
rects=[tuple(round(float(v)-offset,4) for v,offset in zip(row,(100,20,100,20))) for row in
       re.findall(r'\(gr_rect\s+\(start ([\d.]+) ([\d.]+)\)\s+\(end ([\d.]+) ([\d.]+)\)',pcb)]
check((6.,37.9,74.,49.9) in rects and (11.,83.,79.,148.) in rects,"Kühlerkontur")
add('VRM_Boden',(6,37.9,74,49.9),3,5,'Kuehlraum','56697e','Kühlprofil')
for n in range(21):
    add(f'VRM_Rippe_{n+1:02}',region(7+3.3*n,43.9,.8,12),5,16,'Kuehlraum','435469','Kühlprofil')
for ref in ('U101','U102'):
    add('Kontakt_'+ref,region(*loc(ref),6.4,4.4),1.52,3,'Kontakt','4fc1aa','Kontaktbereich inklusive Isolierung')
add('ASIC_Boden',(11,83,79,148),4,7,'Kuehlraum','7c8fa1','Kühlraum')
add('Kontakt_U21',region(*loc('U21'),10,10),1.8,4,'Kontakt','4fc1aa','Kontaktbereich am Chip')
add('Kontakt_U6',region(*loc('U6'),10,10),1.8,4,'Kontakt','4fc1aa','Kontaktbereich am Chip')
check(abs(math.dist(loc('U21'),loc('U6'))-23.5)<.001,'Chipabstand')
def overlap(a,b):
    return tuple(round(min(a[i+3],b[i+3])-max(a[i],b[i]),6) for i in range(3))
def check_fit(items):
    hits=[]
    for a,b in combinations(items,2):
        if 'Modul_unten' in (a,b) and {a,b} & {'J10','J11','Stifte_J10','Stifte_J11'}:continue
        d=overlap(parts[a][0],parts[b][0])
        if min(d)>0: hits.append((a,b,d))
    return hits
hits=check_fit(parts)
check(not hits,f'Gehäuseüberschneidungen {hits}')
csvout=io.StringIO()
cw=csv.writer(csvout,delimiter=';',lineterminator='\n')
cw.writerow(['Ref','Typ','X_min','Y_min','Z_min','X_max','Y_max','Z_max','Grundlage'])
for ref,(v,kind,col,basis) in parts.items():
    cw.writerow([ref,kind,*[f'{n:.4f}' for n in v],basis])
path=here/'Bauraum.csv'
if opt.write: path.write_bytes(csvout.getvalue().encode())
check(path.read_text(encoding='utf-8-sig')==csvout.getvalue(),'Bauraum.csv stimmt nicht überein')
print(len(pos),'Positionen,',len(parts),'Prüfkörper, keine unerwartete Überschneidung in den Modellgrenzen.')
for ref in ('C66','C67','C68','C301','L1','L2','U101','U102'):
    print(ref,'Abstand in Y bzw. negative Überdeckung zum VRM-Boden:',-overlap(parts[ref][0],parts['VRM_Boden'][0])[1])
if not (opt.step or opt.modul): raise SystemExit(0)

from OCP.STEPControl import STEPControl_Reader, STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
from OCP.BRepBndLib import BRepBndLib
from OCP.Bnd import Bnd_Box
from OCP.TopoDS import TopoDS
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.GeomAbs import GeomAbs_Cylinder
def load(file):
    reader=STEPControl_Reader()
    check(reader.ReadFile(str(file))==IFSelect_RetDone,file)
    reader.TransferRoots()
    return reader.OneShape()
def items(shape,typ):
    it=TopExp_Explorer(shape,typ)
    while it.More():
        yield it.Current()
        it.Next()
def box(shape):
    bb=Bnd_Box()
    BRepBndLib.AddOptimal_s(shape,bb,False,False)
    return tuple(round(v,4) for v in bb.CornerMin().Coord()+bb.CornerMax().Coord())
if opt.modul:
    digest=hashlib.sha256(opt.modul.read_bytes()).hexdigest()
    check(digest=='d33dc105aa1e25a1408f3effda5a59319ef69044984d57ccb6d482bb78a589a5','Anderer Modulstand')
    display=load(opt.modul)
    check(box(display)==(-12.975,-1.2,-6.38,13.3376,60.7822,3.5),'Modulabmessungen')
    got=set()
    for f in items(display,TopAbs_FACE):
        u=BRepAdaptor_Surface(TopoDS.Face(f))
        if u.GetType()!=GeomAbs_Cylinder: continue
        c=u.Cylinder()
        if abs(c.Axis().Direction().Z())>.99 and min(abs(c.Radius()-rr) for rr in (.7016,.8016))<.0002:
            x,y,z=c.Location().Coord()
            got.add((round(ox-y,4),round(oy+x,4)))
    socket=(a1/'hardware/OpenNexusS2.pretty/Sock12.kicad_mod').read_text(encoding="utf-8-sig")
    pads=re.findall(r'\(pad "\d+" thru_hole \w+ \(at ([-.0-9]+) ([-.0-9]+)',socket)
    exp=[loc(row,float(x),float(y)) for x,y in pads for row in ('J10','J11')]
    check(len(got)==len(exp)==24,got)
    err=max(min(math.dist(p,q) for q in got) for p in exp)
    check(err<.002,'Versatz im Steckbild')
    print(f'LILYGO · 24 Achsen, größte Abweichung im CAD nach Ausrichtung {err:.4f} mm')
if not opt.step: raise SystemExit(0)

from OCP.gp import gp_Pnt, gp_Trsf, gp_Vec
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString as Txt
from OCP.XCAFDoc import XCAFDoc_DocumentTool, XCAFDoc_ColorGen
from OCP.Quantity import Quantity_Color,Quantity_TOC_sRGB
from OCP.TDataStd import TDataStd_Name
from OCP.STEPCAFControl import STEPCAFControl_Writer
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.TopLoc import TopLoc_Location
doc=TDocStd_Document(Txt("BinXCAF"))
st=XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())
ct=XCAFDoc_DocumentTool.ColorTool_s(doc.Main())
assembly=st.NewShape()
def export(ref,shape,col):
    label=st.AddShape(shape,False)
    TDataStd_Name.Set_s(label,Txt(ref))
    ct.SetColor(label,Quantity_Color(*(c/255 for c in bytes.fromhex(col)),Quantity_TOC_sRGB),XCAFDoc_ColorGen)
    inst=st.AddComponent(assembly,label,TopLoc_Location())
    TDataStd_Name.Set_s(inst,Txt(ref))
pcb_solid=load(here/'Open-Nexus-S2.step')
check(box(pcb_solid)==(0,-165,0,90,0,1.51),'KiCad-Körper abweichend')
shift=gp_Trsf()
shift.SetTranslation(gp_Vec(0,0,-1.555))
export('R1_KiCad',BRepBuilderAPI_Transform(pcb_solid,shift,True).Shape(),'172e33')
for ref,(v,kind,col,basis) in parts.items():
    if kind=='Reserve': continue
    x,y,z,u,w,t=v
    export(ref,BRepPrimAPI_MakeBox(gp_Pnt(x,-w,z),u-x,w-y,t-z).Shape(),col)
st.UpdateAssemblies()
TDataStd_Name.Set_s(assembly,Txt("Open Nexus S2 R1 - envelope only"))
wr=STEPCAFControl_Writer()
wr.SetNameMode(True)
wr.SetColorMode(True)
check(wr.Transfer(doc,STEPControl_AsIs),'STEP-Transfer')
check(wr.Write(str(opt.step))==IFSelect_RetDone,'STEP-Ausgabe')
again=load(opt.step)
solids=list(items(again,TopAbs_SOLID))
check(len(solids)==len(parts),'Anzahl der Volumenkörper')
check(all(BRepCheck_Analyzer(s).IsValid() for s in solids),'Ungültige STEP-Geometrie')
print(len(solids),'gültige STEP-Volumenkörper einschließlich Träger. Gesamtgrenzen',box(again))
