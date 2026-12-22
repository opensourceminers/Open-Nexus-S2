"""DC sheet and via model for the saved S2 R1 copper. No ampacity or thermal rating."""
import argparse
import contextlib
import io
import os
import re
from collections import defaultdict
from math import pi

for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import numpy as np
from scipy import sparse
from scipy.sparse import csgraph
from scipy.sparse.linalg import cg
import pyamg
import shapely as sh
with contextlib.redirect_stdout(io.StringIO()):
    from kupfer import layout, blocks, field, nums, pads, need

LAYERS = ["F.Cu", "In1.Cu", "In2.Cu", "In3.Cu", "In4.Cu", "B.Cu"]
RHO = 1.72e-5   # ohm mm, assumed at 20 deg C
FOIL = .035     # mm
WALL = .020    # mm, illustrative barrel plating
PITCH = .309   # mm between nominal copper centre lines
PHASE = 34.90  # A, ideal current sharing
# Each port is assumed equipotential. Currents enter at positive terminals.
# The return path only models a closed loop at the two regulator grounds.
PHASE_GND = set(range(13,21)) | {41}
PORTS = {
    "SW1": [("U101", set(range(8,13)), PHASE), ("L1", {1}, -PHASE)],
    "SW2": [("U102", set(range(8,13)), PHASE), ("L2", {1}, -PHASE)],
    "CORE": [("L1", {2}, PHASE), ("L2", {2}, PHASE), ("U6", {31}, -2*PHASE)],
    "MID": [("U6", {32}, 2*PHASE), ("U21", {31}, -2*PHASE)],
    "GND": [("U101", PHASE_GND, -PHASE), ("U102", PHASE_GND, -PHASE), ("U21", {32}, 2*PHASE)]
}

def geometry(name):
    copper = defaultdict(list)
    contacts = [[] for _ in PORTS[name]]
    barrels = []
    for z in blocks(layout,"zone"):
        if field(z,"net") != name:
            continue
        for p in blocks(z,"filled_polygon",2):
            pts = [(float(x),float(y)) for x,y in re.findall(r"\(xy ([\d.]+) ([\d.]+)\)",p)]
            # KiCad stores interior holes using a double edge to the outer contour.
            copper[field(p,"layer")].append(sh.Polygon(pts).buffer(0))
    for t in blocks(layout,"segment"):
        if field(t,"net")==name:
            line=sh.LineString([nums(t,"start"),nums(t,"end")])
            copper[field(t,"layer")].append(line.buffer(nums(t,"width")[0]/2))
    for v in blocks(layout,"via"):
        if field(v,"net")==name:
            barrels.append((*nums(v,"at"),nums(v,"drill")[0],nums(v,"size")[0]))
    for ref,pin,n,x,y,w,h,side in pads:
        if n!=name:
            continue
        if side=="*":
            # Other plated connector holes are not modelled as return paths.
            if ref in ("U101","U102") and pin=="41":
                barrels.append((x,y,.30,w))
            continue
        pad=sh.box(x-w/2,y-h/2,x+w/2,y+h/2)
        copper[side].append(pad)
        for k,(device,pins,_) in enumerate(PORTS[name]):
            if ref==device and int(pin) in pins:
                need(side=="F.Cu","Unexpected port side")
                contacts[k].append(pad)
    for x,y,_,d in barrels:
        disk=sh.Point(x,y).buffer(d/2)
        for l in LAYERS:
            copper[l].append(disk)
    need(all(contacts),"Missing port")
    return {l:sh.union_all(s) for l,s in copper.items()},contacts,barrels

def laplace(a,b,g,current,probes=None):
    """Solve on the connected component of terminal 0, grounding the last terminal."""
    n=int(max(a.max(),b.max())+1)
    adj=sparse.coo_matrix((g,(a,b)),shape=(n,n)).tocsr()
    adj=adj+adj.T
    _,labels=csgraph.connected_components(adj,directed=False)
    m=len(current)
    need(np.all(labels[:m]==labels[0]),"Port disconnected at this grid size")
    keep=labels==labels[0]
    keep[m-1]=False
    M=sparse.diags(np.asarray(adj.sum(axis=1)).ravel())-adj
    A=M[keep][:,keep].tocsr()
    rhs=np.zeros(A.shape[0])
    rhs[:m-1]=current[:-1]
    need(abs(sum(current))<1e-8,"Unbalanced current")
    amg=pyamg.ruge_stuben_solver(A)
    v,info=cg(A,rhs,rtol=1.e-9,atol=0.,maxiter=500, M=amg.aspreconditioner())
    need(info==0 and np.linalg.norm(A@v-rhs)<1.e-6,"DC solver failed")
    full=np.zeros(n)
    full[keep]=v
    power=float(np.dot(current,full[:m]))
    check=float(np.sum(g*(full[a]-full[b])**2))
    need(abs(power-check)<1.e-6, "Power imbalance")
    if probes:
        for ref,k in probes.items():
            need(k>=0 and labels[k]==labels[0],ref+' surface disconnected')
        print('  ' + '  '.join('%s = %+.3f mV'%(ref,full[k]*1000) for ref,k in probes.items()) + ' (relative to last port)')
    return full[:m],power,len(rhs)


def run(name,step,geom):
    copper, contacts, holes=geom
    probes={}
    npads=len(contacts)
    nx=len(holes)
    all_a,all_b,all_g=[],[],[]
    offset=npads+6*nx
    for level,l in enumerate(LAYERS):
        if l not in copper:
            continue
        shape=copper[l]
        sh.prepare(shape)
        left,top,right,bottom=shape.bounds
        xs=np.arange(left+step/2,right,step)
        ys=np.arange(top+step/2,bottom,step)
        active=sh.contains_xy(shape,xs[None,:],ys[:,None])
        grid=np.full(active.shape,-1,dtype=np.int32)
        count=active.sum()
        grid[active]=np.arange(offset,offset+count,dtype=np.int32)
        offset+=count
        # Treat the drilled area as an equipotential disk with a vertical
        # annular conductor to each neighbouring plane. Tie disks that lie
        # within a terminal to its potential, including pads with filled vias.
        mapping=np.arange(offset,dtype=np.int32)
        for k,(x,y,d,outer) in enumerate(holes):
            ix=np.flatnonzero(abs(xs-x)<=d/2)
            iy=np.flatnonzero(abs(ys-y)<=d/2)
            row,col=np.nonzero((xs[ix][None,:]-x)**2+(ys[iy][:,None]-y)**2<=(d/2)**2)
            need(len(row)>0,"Via missed, choose finer step")
            grid[iy[row],ix[col]]=npads+level*nx+k
        if level==0:
            for j,cc in enumerate(contacts):
                for pad in cc:
                    x0,y0,x1,y1=pad.bounds
                    cells=grid[np.ix_((ys>y0)&(ys<y1),(xs>x0)&(xs<x1))]
                    need(cells.size>0 and cells.min()>=npads, "Port mesh error")
                    mapping[cells]=j
            grid[active]=mapping[grid[active]]
            topmap=mapping[:npads+nx].copy()
        for ref,pin,net,x,y,w,h,side in pads:
            if side==l and name==net and ref in ('C63','C61','R340','R341','U20','U16','U22','U27'):
                probes[ref+'.'+pin]=grid[np.argmin(abs(ys-y)),np.argmin(abs(xs-x))]
        for u,v in [(grid[1:,:],grid[:-1,:]),(grid[:,1:],grid[:,:-1])]:
            keep=(u>=0)&(v>=0)&(u!=v)
            all_a.append(u[keep])
            all_b.append(v[keep])
            all_g.append(np.full(len(all_a[-1]),FOIL/RHO))
    if nx:
        for i in range(5):
            a=np.arange(npads+i*nx,npads+(i+1)*nx,dtype=np.int32)
            all_a.append(a if i else topmap[a])
            all_b.append(a+nx)
            all_g.append(np.array([pi*d*WALL/(RHO*PITCH) for _,_,d,_ in holes]))
    current=[p[2] for p in PORTS[name]]
    I=sum(i for i in current if i>0)
    v,p,n=laplace(np.concatenate(all_a),np.concatenate(all_b),np.concatenate(all_g),current,probes)
    print(f"{name:4} h={step:.3f} mm  n={n:8}  {1e3*p/I**2:.4f} mOhm  "
          f"{1e3*p/I:.2f} mV  {p:.3f} W  ports(mV)={np.round(v*1000,2)}",flush=True)
    return p

def sanity():
    # 10 identical squares in series with 5 independent rows in parallel.
    a=np.arange(50).reshape(5,10)+2
    b=a+1
    a[:,0]=0
    b[:,-1]=1
    _,p,_=laplace(a.ravel(),b.ravel(),np.full(50,FOIL/RHO),[1.,-1.])
    need(abs(p-2*RHO/FOIL)<1.e-10,"Sheet calibration")

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("nets",nargs="*",default=list(PORTS))
    args=cli.parse_args()
    sanity()
    for name in args.nets:
        geo=geometry(name)
        steps=(.040,.020) if name.startswith("SW") else (.180,.120)
        values=[run(name,h,geo) for h in steps]
        print("Mesh difference: %.2f %%"%(100*abs(values[0]/values[1]-1)),flush=True)
