"""Prüfung der exportierten R1-Dateien und der Netzliste. Python 3.10+."""
import argparse, csv, hashlib, json, os, re, subprocess, tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
HW=ROOT/'hardware'/'Open-Nexus-S2'
def check(expr,msg):
    if not expr: raise ValueError(msg)
def table(name,sep=';'):
    with (ROOT/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f, delimiter=sep))
def index(rows,key):
    result={r[key]:r for r in rows}
    check(len(result)==len(rows),'Doppelte Referenz')
    return result
def validate(xml):
    dom=ET.parse(xml)
    bom=index(table('bom/BOM.csv'),'Ref')
    pos=index(table('bom/Positionen-KiCad.csv',','),'Ref')
    comps={v.get('ref'):v for v in dom.findall('./components/comp')}
    check(bom.keys()==pos.keys()==comps.keys() and len(comps)==219,'Positionen')
    for ref,b in bom.items():
        p=pos[ref]
        check(comps[ref].findtext('value')==b['Wert']==p['Val'],ref+' Wert')
        check(comps[ref].findtext('footprint').split(':')[-1]==b['Geometrie R1']==p['Package'],ref+' Footprint')
        check(p['Side']=={'F':'top','B':'bottom'}[b['Seite']],ref+' Seite')
        check(abs(float(p['PosX'])-float(b['X mm'])-100)<.0001 and abs(float(p['PosY'])+float(b['Y mm'])+20)<.0001,ref+' XY')
        check((float(b['Winkel'])-float(p['Rot']))%360==0,ref+' Winkel')
    matrix=table('docs/Pinmatrix.csv')
    pins={(t['Ref'],int(t['Pad'])):t['Netz'] for t in matrix}
    exported={}
    nc=0
    for net in dom.findall('./nets/net'):
        name=net.get('name')
        if name.startswith('unconnected-'):
            check(len(net)==1,'NC mit mehreren Kontakten')
            nc+=1
            name='-'
        for node in net.findall('node'):
            key=node.get('ref'),int(node.get('pin'))
            check(key not in exported,'Pin mehrfach belegt')
            exported[key]=name
    diff={k for k in set(pins)|set(exported) if pins.get(k)!=exported.get(k)}
    check(len(matrix)==len(pins)==len(exported)==741 and not diff,f'Pinmatrix {sorted(diff)[:4]}')
    print(f'{len(comps)} Positionen in Stückdaten, KiCad-Positionen und Schaltplan konsistent.')
    print(f'{len(pins)} logische Pins, {len(set(pins.values())-{"-"})} benannte Netze und {nc} einzeln isolierte Pins.')
    def at(ref,pinlist,values):
        vals=values.split()
        check(len(pinlist)==len(vals),ref)
        for pin,val in zip(pinlist,vals):
            check(pins[ref,pin]==val,f'{ref}.{pin} erwartet {val}')
    def chain(ref,values):
        at(ref,range(1,len(values.split())+1),values)
    for u,base,top,low,high in [('U21','GND','MID','V08','V12'),('U6','MID','CORE','H08','H12')]:
        at(u,[4,13,14,15,16,17,18,27,31,32],f'{base} {base} {low} {high} {high} {low} {base} {base} {top} {base}')
    at('U21',[5,6,7,8,19,22,23,24,25,26],'RST12 TX12 RX12 CLK25 - BO0 - RI0 CO0 RST0')
    at('U6',[5,6,7,8,9,19,22,23,24,25,26],'- - END_RI - - MID RST1 CI1 RO1 CLK1 BI1')
    for ref,net in [('U19','V12'),('U20','V08'),('U16','H12'),('U18','H08')]:
        chain(ref,'AUX5 '+('MID EN_H' if net.startswith('H') else 'GND EN_LDO')+' - '+net)
    chain('D4','EN_H EN_LDO')
    chain('R100','EN_H MID')
    chain('U23','V12 GND CLK25 V12')
    chain('U27','H12 MID CLK1 H12')
    chain('U22','AOUT AM AP AUX5 BP BM BOUT COUT CM CP GND DP DM DOUT')
    for i,(signal,target) in enumerate(zip(['CO0','RST0','BO0','RO1'],['CI1','RST1','BI1','RI0'])):
        letter='ABCD'[i]
        for j,(a,b) in enumerate(zip([signal,('GND' if i==3 else 'MID'),('MID' if i==3 else 'GND'),letter+'OUT'],'PPMM')):
            r='R'+str(701+4*i+j)
            chain(r,a+' '+letter+b)
            check(bom[r]['Wert']=='1k 0.1%',r+' Widerstand')
        r='R'+str(717+i)
        chain(r,letter+'OUT '+target)
        check(bom[r]['Wert']=='33R',r+' Widerstand')
    # Controllerbereich. Sollbelegung von R1.
    chain('U3','GND POR_N 3V3')
    chain('C54','3V3 GND')
    chain('R22','LAN_RST POR_N')
    at('U2',[37],'LAN_RST')
    chain('U17','- GND GND GND SDA5 SCL5 AUX5 AUX5')
    chain('C65','AUX5 GND')
    chain('R67','3V3 GATE3')
    for q,r,low,n in [('Q1','R69','SCL','R202'),('Q2','R70','SDA','R201')]:
        chain(q,'GATE3 '+low+' '+low+'5')
        chain(r,low+'5 AUX5')
        chain(n,'3V3 '+low)
        for part in (r,n):
            check(bom[part]['Wert']=='4k7',part+' Pull-up')
    chain('U24','GND GND RST12 TX12 RX12 GND V12 V12 SHIFT_OE GND - UART_RX UART_TX ASIC_RST 3V3 V12')
    for ref,mpn,fp,rot in [('U3','GSR809SZF','SOT23',0),('U17','AT24C04C-SSHM-T','SOIC8',270),
                           ('Q1','UMW 2N7002','SOT23',0),('Q2','UMW 2N7002','SOT23',0),
                           ('U24','SN74AVC4T774PWR','TSSOP16',180)]:
        check(bom[ref]['MPN']==mpn and pos[ref]['Package']==fp,ref+' Bestückung')
        check(float(pos[ref]['Rot'])%360==rot and pos[ref]['Side']=='top',ref+' Ausrichtung')
        check(float(pos['J11']['PosY'])<float(pos[ref]['PosY'])<float(pos['J10']['PosY']),ref+' Modulbereich')
    check('R210' not in bom and 'C210' not in bom,'Altes RC-Glied am Reset')
    for net,nodes in [('POR_N',{'U3.2','R22.2'}),('LAN_RST',{'R22.1','U2.37'}),
                      ('SDA5',{'Q2.3','R70.1','U17.5'}),('SCL5',{'Q1.3','R69.1','U17.6'}),
                      ('GATE3',{'Q1.1','Q2.1','R67.2'})]:
        check({f'{r}.{i}' for (r,i),name in exported.items() if name==net}==nodes,net+' falsche Teilnehmer')
    print('U3, U17, Q1, Q2 und U24 mit Einbauseite, Drehung und Netzen der R1-Schaltung abgeglichen.')
    chain('F1','RAW12 VIN12')
    chain('F2','RAW12 AUXIN')
    chain('R607','VR_EN EN_LDO')
    chain('R340','CORE SENSE_P')
    chain('R341','GND SENSE_N')
    at('U101',[27,33,34],'VR_EN SENSE_P SENSE_N')
    for i in [1,2]:
        chain('L'+str(i),f'SW{i} CORE')
        at('U10'+str(i),[21,27,35,38,39,40],'VIN12 VR_EN SHARE SYNC BCX_CLK BCX_DAT')
    chain('J10','- ASIC_RST LAN_IRQ - LAN_CS SPI_MOSI SPI_SCK SPI_MISO - - GND MOD_5V')
    chain('J11','GND GND SCL SDA UART_RX UART_TX EN_LDO RGB_IO - GND GND -')
    print('Beide Spannungsbereiche, ASIC-Kette, Versorgungsfreigabe, Rückführung, Steckleisten und Takte entsprechen der R1-Spezifikation.')
    ipc=ET.parse(ROOT/'DFM/Open-Nexus-S2-IPC2581.xml')
    placement={item.get("refDes"):item.get("layerRef") for item in ipc.findall(".//{*}Component")}
    check(placement=={r:b["Seite"]+".Cu" for r,b in bom.items()},"IPC-2581 Bestückungslagen")
    rows=(ROOT/"DFM/Open-Nexus-S2.d356").read_text(encoding="ascii").splitlines()
    check(rows[-1].strip()=="999","IPC-D-356 Abschluss")
    nc_names={s.split()[1][5:] for s in rows if s.startswith("P  NNAME") and "unconnected-" in s}
    found=Counter()
    for line in rows:
        if line[:3] not in ("317","327"): continue
        r,pin,net=line[20:26].strip(),line[27:31].strip(),line[3:20].strip()
        if r=="VIA": continue
        key=(r,int(pin))
        check(pins[key]==("-" if net in nc_names else net),str(key)+" Prüfnetz")
        found[key]+=1
    check(found.keys()==pins.keys(),"IPC-D-356 Pinzahl")
    check(all(found[r,31]==34 and found[r,32]==29 for r in ("U6","U21")),"ASIC-Pads")
    print(f"IPC-D-356 mit {sum(found.values())} Kontaktflächen über alle {len(found)} logischen Kontakte geprüft. IPC-2581 enthält {len(placement)} zugeordnete Bauteile.")
    cam=ROOT/'DFM/CAM' 
    job=json.loads(next(cam.glob('*.gbrjob')).read_text(encoding='utf-8-sig'))
    check(job['GeneralSpecs']['LayerNumber']==6 and len(list(cam.glob('*.gbr')))==13,'Gerber')
    check({f['Path'] for f in job['FilesAttributes']}=={f.name for f in cam.glob('*.gbr')},'CAM-Dateiliste')
    check(len(list(cam.glob('*.drl')))==2,'Bohrsätze')
    for path in cam.glob('*.gbr'):
        check(path.read_bytes().strip().endswith(b'M02*'),path.name)
    for path in cam.glob('*.drl'):
        check(path.read_bytes().strip().endswith(b'M30'),path.name)
    print('6 Lagen, Dateizahl und Endmarken von 13 Gerber- und 2 Bohrdateien geprüft.')
    if (ROOT/'SHA256SUMS.txt').exists():
        for row in (ROOT/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
            h,n=row.split('  ',1)
            check(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()==h,n+' geändert')
        print('Prüfsummen vollständig abgeglichen.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--xml',type=Path,help='KiCad XML verwenden und ERC/DRC überspringen')
    ap.add_argument('--cli',default=os.getenv('KICAD_CLI','kicad-cli'))
    arg=ap.parse_args()
    if arg.xml: validate(arg.xml)
    else:
        with tempfile.TemporaryDirectory() as d:
            base=Path(d)
            sch=str(HW.with_suffix('.kicad_sch'))
            pcb=str(HW.with_suffix('.kicad_pcb'))
            for sub in [['sch','erc','--exit-code-violations','--severity-error','--severity-warning','-o',str(base/'erc.txt'),sch],
                        ['pcb','drc','--schematic-parity','--exit-code-violations','--severity-error','--severity-warning','-o',str(base/'drc.txt'),pcb],
                        ['sch','export','netlist','--format','kicadxml','-o',str(base/'net.xml'),sch]]:
                subprocess.run([arg.cli]+sub,check=True)
            validate(base/'net.xml')

