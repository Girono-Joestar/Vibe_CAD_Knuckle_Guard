"""D3Q19 lattice-Boltzmann flow around a hand and grip, with or without the knuckle guard.

    python lbm.py 0    # hand only
    python lbm.py 1    # hand + guard
"""
import json
import sys
import time
from pathlib import Path

import numba as nb
import numpy as np

from voxelize import fraction_inside, read_stl

HERE = Path(__file__).resolve().parent
withg=int(sys.argv[1])
dx=3.0; X0,Y0,Z0=-231.0,285.0,-150.0; NX,NY,NZ=124,150,100
solid=np.zeros((NX,NY,NZ),np.uint8)
xc=X0+(np.arange(NX)+0.5)*dx; yc=Y0-(np.arange(NY)+0.5)*dx; zc=Z0+(np.arange(NZ)+0.5)*dx
Xg,Yg,Zg=np.meshgrid(xc,yc,zc,indexing='ij')
# hand (label 1) and bare grip
grip=(Yg**2+Zg**2<16.5**2)&(Xg>-116)&(Xg<-6)
hand=(Yg**2+Zg**2<30**2)&(Xg>-100)&(Xg<-10)
solid[grip|hand]=1
if withg:
    # guard (label 2): cells at least 35 % filled by either part
    frac=sum(fraction_inside(read_stl(HERE.parent/'stl'/f'{n}.stl'),X0,Y0,Z0,(NX,NY,NZ),dx)
             for n in ('Backbone_6061','Shield'))
    solid[(frac>=0.35)&(solid==0)]=2
print('solid cells hand',(solid==1).sum(),'guard',(solid==2).sum())
C=np.array([(0,0,0),(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1),(1,1,0),(-1,-1,0),(1,-1,0),(-1,1,0),(1,0,1),(-1,0,-1),(1,0,-1),(-1,0,1),(0,1,1),(0,-1,-1),(0,1,-1),(0,-1,1)],np.int64)
W=np.array([1/3]+[1/18]*6+[1/36]*12,np.float32)
OPP=np.array([0,2,1,4,3,6,5,8,7,10,9,12,11,14,13,16,15,18,17])
U0=0.08; Re=1.4e5; nu0=U0*(105/dx)/Re; tau0=3*nu0+0.5
def feq(rho,u):
    cu=3*(C@u); return (W*rho*(1+cu+0.5*cu*cu-1.5*(u@u))).astype(np.float32)
FIN=feq(1.0,np.array([0,U0,0.0]))
@nb.njit(parallel=True,fastmath=True)
def step(f,g,solid,tau0,cs2):
    NX,NY,NZ=solid.shape
    Fx=np.zeros((NX,3)); Fy=np.zeros((NX,3))
    for i in nb.prange(NX):
        fl=np.empty(19,np.float32); fe=np.empty(19,np.float32)
        for j in range(NY):
            for k in range(NZ):
                if solid[i,j,k]: continue
                if i==0 or i==NX-1 or k==0 or k==NZ-1 or j==0:
                    for q in range(19): g[q,i,j,k]=FIN[q]
                    continue
                if j==NY-1:
                    for q in range(19): g[q,i,j,k]=g[q,i,j-1,k]
                    continue
                for q in range(19):
                    a=i-C[q,0]; b=j-C[q,1]; c=k-C[q,2]
                    s=solid[a,b,c]
                    if s:
                        v=f[OPP[q],i,j,k]; fl[q]=v
                        lab=s-1
                        if lab==0:
                            Fx[i,0]-=2*v*C[q,0]; Fx[i,1]-=2*v*C[q,1]; Fx[i,2]-=2*v*C[q,2]
                        else:
                            Fy[i,0]-=2*v*C[q,0]; Fy[i,1]-=2*v*C[q,1]; Fy[i,2]-=2*v*C[q,2]
                    else: fl[q]=f[q,a,b,c]
                r=0.0; ux=0.0; uy=0.0; uz=0.0
                for q in range(19):
                    r+=fl[q]; ux+=fl[q]*C[q,0]; uy+=fl[q]*C[q,1]; uz+=fl[q]*C[q,2]
                ux/=r; uy/=r; uz/=r; uu=ux*ux+uy*uy+uz*uz
                pxx=0.0;pyy=0.0;pzz=0.0;pxy=0.0;pxz=0.0;pyz=0.0
                for q in range(19):
                    cu=C[q,0]*ux+C[q,1]*uy+C[q,2]*uz
                    fe[q]=W[q]*r*(1+3*cu+4.5*cu*cu-1.5*uu)
                    n=fl[q]-fe[q]
                    pxx+=n*C[q,0]*C[q,0]; pyy+=n*C[q,1]*C[q,1]; pzz+=n*C[q,2]*C[q,2]
                    pxy+=n*C[q,0]*C[q,1]; pxz+=n*C[q,0]*C[q,2]; pyz+=n*C[q,1]*C[q,2]
                Q=np.sqrt(pxx*pxx+pyy*pyy+pzz*pzz+2*(pxy*pxy+pxz*pxz+pyz*pyz))
                tau=0.5*(tau0+np.sqrt(tau0*tau0+18*1.41421356*cs2*Q/r))
                for q in range(19): g[q,i,j,k]=fl[q]-(fl[q]-fe[q])/tau
    return Fx.sum(0),Fy.sum(0)
f=np.empty((19,NX,NY,NZ),np.float32); f[:]=FIN[:,None,None,None]; g=f.copy()
N=int(sys.argv[2]) if len(sys.argv)>2 else 3600; avg0=N//2; um=np.zeros((3,NX,NY,NZ),np.float32); n=0; Fh=np.zeros(3); Fg=np.zeros(3); nf=0; hist=[]
t0=time.time()
for it in range(N):
    a,b=step(f,g,solid,tau0,0.17**2); f,g=g,f
    if it>=avg0:
        Fh+=a; Fg+=b; nf+=1
        if it%20==0:
            r=f.sum(0)
            for d in range(3): um[d]+=np.tensordot(C[:,d].astype(np.float32),f,1)/r
            n+=1
    if it%300==0:
        hist.append((it,float(a[1]),float(b[1])))
        print(it,round(time.time()-t0),'drag hand %.3f guard %.3f'%(a[1],b[1]),flush=True)
        assert np.isfinite(a[1]+b[1]),'unstable'
um/=n; um[:,solid>0]=0; Fh/=nf; Fg/=nf
q=0.5*U0**2
CdA=lambda F: F[1]/q*(dx/1000)**2
# hand zone: air just ahead of the hand
zone=(Yg>30)&(Yg<50)&(np.abs(Zg)<30)&(Xg>-100)&(Xg<-10)
sp=um[1]/U0
out=dict(withg=withg,CdA_hand=float(CdA(Fh)),CdA_guard=float(CdA(Fg)),zone_mean=float(sp[zone].mean()),zone_speed=float((np.linalg.norm(um,axis=0)/U0)[zone].mean()),
         frontal_hand=float((solid==1).any(1).sum()*(dx/1000)**2),frontal_guard=float((solid==2).any(1).sum()*(dx/1000)**2))
print(out); (HERE/'results').mkdir(exist_ok=True); (HERE/'out').mkdir(exist_ok=True)
json.dump(out,open(HERE/'results'/f'lbm{withg}.json','w'),indent=2)
np.savez_compressed(HERE/'out'/f'lbm{withg}.npz',um=um/U0,solid=solid,xc=xc,yc=yc,zc=zc)
