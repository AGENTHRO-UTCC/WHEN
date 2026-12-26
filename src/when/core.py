"""Independent exact geometry primitives for the frozen WHEN rule."""
from __future__ import annotations
from fractions import Fraction
from hashlib import sha256
import json
import numpy as np

Q = 1 << 40

def stream_seed(root: int, *parts) -> int:
    raw = json.dumps([root, *parts], separators=(",", ":"), sort_keys=False).encode()
    return int.from_bytes(sha256(raw).digest()[:8], "big")

def integers(n: int, root: int, *parts):
    rng = np.random.Generator(np.random.PCG64(stream_seed(root, *parts)))
    return rng.integers(0, Q, size=(n, 2), dtype=np.uint64)

def fraction_e(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(str(value))

def event_fractions(xu, e):
    e = fraction_e(e)
    return [(Fraction(int(x), Q), Fraction(int(u), Q)) for x, u in xu]

def edge_exact(a, b, e, k):
    """Strict edge, preserving the original-chart spatial cap."""
    x1,u1 = a; x2,u2 = b; e = fraction_e(e); r = 1 + e
    dx = x2-x1+k
    dt = (u2+r*x2) - (u1+r*x1) + k*r
    return Fraction(0) < dx < Fraction(1) and dt > abs(dx), dx, dt

def edge_float(a, b, e, k):
    x1,u1 = a; x2,u2 = b; r = 1.0 + float(e)
    dx = x2-x1+k; dt = (u2+r*x2)-(u1+r*x1)+k*r
    return 0.0 < dx < 1.0 and dt > abs(dx)

def oracle(xu, e, plane=False, unrestricted=False, K=1):
    pts = event_fractions(xu, e)
    edges=[]
    ks=range(-K,K+1) if unrestricted else range(0,2)
    for i,a in enumerate(pts):
        for j,b in enumerate(pts):
            if i==j and plane: continue
            for k in ks:
                ok,dx,dt=edge_exact(a,b,e,k) if not plane else (Fraction(0)<b[0]-a[0]<1 and b[1]-a[1] > abs(b[0]-a[0]), b[0]-a[0], b[1]-a[1])
                if ok: edges.append((i,j,k,dx,dt))
    adj=[[] for _ in pts]
    for i,j,k,dx,dt in edges: adj[i].append((j,k,dx,dt))
    # Reachability is enough for a directed cycle and avoids sharing D.
    for start in range(len(pts)):
        stack=[(start,[])] ; seen=set()
        while stack:
            v,path=stack.pop()
            for w,k,dx,dt in adj[v]:
                if w==start:
                    return True, [(v,w,k,dx,dt), *path]
                if (v,w) not in seen and len(path)<len(pts):
                    seen.add((v,w)); stack.append((w,path+[(v,w,k,dx,dt)]))
    return False, []

def detector_D(xu, e):
    """Fast detector restricted to the declared strict translation task."""
    ef=float(e)
    if ef <= 0: return False, None
    y=np.asarray(xu[:,1],dtype=np.float64)/Q + ef*np.asarray(xu[:,0],dtype=np.float64)/Q
    order=np.argsort(y, kind="mergesort")
    groups=[]
    for idx in order:
        if not groups or y[idx] != y[groups[-1][0]]: groups.append([int(idx)])
        else: groups[-1].append(int(idx))
    for A,B in zip(groups,groups[1:]):
        if y[B[0]]-y[A[0]] < ef and min(xu[A,0]) < max(xu[B,0]):
            i=min(A,key=lambda q: int(xu[q,0])); j=max(B,key=lambda q: int(xu[q,0]))
            if detector_certificate(xu,i,j,e): return True,(i,j)
    return False,None

def detector_certificate(xu,i,j,e):
    a,b=event_fractions(xu[[i,j]],e)
    return edge_exact(a,b,e,0)[0] and edge_exact(b,a,e,1)[0]

def edge_C_int(a, b, e, k):
    """Certified integer filter: no tolerance, no float conversion."""
    ef=fraction_e(e); A=ef.numerator; B=ef.denominator
    xi,ui=map(int,a); xj,uj=map(int,b); D=xj-xi+k*Q
    if not (0 < D < Q): return False
    # Q*B*(dt-|dx|) = B*dU + (B+A)*D - B*abs(D).
    dU=uj-ui
    return B*dU+(B+A)*D-B*abs(D) > 0

def detector_C(xu, e):
    """Independent exact filter with the same finite strict rule as O."""
    n=len(xu)
    for i in range(n):
        for j in range(i+1,n):
            if xu[j,0]>xu[i,0]: k1,k2=0,1
            elif xu[j,0]<xu[i,0]: k1,k2=1,0
            else: continue
            if edge_C_int(xu[i],xu[j],e,k1) and edge_C_int(xu[j],xu[i],e,k2): return True,(i,j)
    return False,None

def graph_float_B(xu,e):
    pts=np.asarray(xu,dtype=np.float64)/Q; r=1+float(e); n=len(pts)
    for i in range(n):
        for j in range(n):
            if i==j: continue
            for k in (0,1):
                dx=pts[j,0]-pts[i,0]+k; dt=pts[j,1]-pts[i,1]+r*(pts[j,0]-pts[i,0]+k)
                if 0<dx<1 and dt>abs(dx):
                    # reverse edge is checked directly
                    dx2=pts[i,0]-pts[j,0]+(1-k); dt2=pts[i,1]-pts[j,1]+r*(pts[i,0]-pts[j,0]+1-k)
                    if 0<dx2<1 and dt2>abs(dx2): return True
    return False
