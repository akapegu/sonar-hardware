"""Subtractive roundovers for the v2.7 lower rims, in assembly coordinates.

Each row is a horizontal section, from Z = -22 to -7 in 1 mm steps.
The first column is the outer X position. Each following group of four
specifies Y, dY/dX, radius in X and radius in Y for the front and rear.
The deeper rear radius blends out the ledge where the pod meets the rim.
"""
import numpy as np
from manifold3d import Mesh64,Manifold
from prototype_v26 import smooth, BOX

# X out, front depth, front slope, rx, ry, rear depth, rear slope, rx, ry
TABLE = np.array([
[55.05, 2.90,.55, .8,1.1, 12.3,.145,1.0,1.0], # z=-22
[55.83, 3.07,.55, .9,1.1, 12.2,.145,1.4,1.4],
[56.62, 3.52,.56,1.1,1.2, 12.23,.145,2.00,1.95],
[57.37, 3.98,.54,1.4,1.5,12.28,.145,2.60,2.6],
[58.07, 4.37,.55,1.9,1.8,12.38,.145,3.21,3.34],
[58.83, 4.69,.52,2.3,2.0,12.24,.14,3.57,3.79],
[59.78, 4.98,.48,2.6,2.01,11.31,.175,3.38,2.95],
[60.86, 5.21,.43,2.6,1.95,10.57,.215,3.05,1.89],
[61.94, 5.36,.39,2.4,1.88,10.49,.215,2.76,1.55],
[62.90, 5.46,.38,2.0,1.8,10.60,.215,2.04,1.29],
[63.66, 5.53,.365,1.8,1.7,10.8,.215,1.3,1.10],
[64.17, 5.55,.36,1.7,1.66,11.04,.215,1.2,1.02],
[64.51, 5.56,.36,1.45,1.6,11.30,.215,1.0,.97],
[64.84, 5.54,.36,1.4,1.5,11.55,.215,1.0,.95],
[65.33, 5.47,.36,1.4,1.5,11.75,.215,1.0,.95],
[65.9, 5.44,.36,1.4,1.5,11.9,.215,1.0,.95],
])

def corner_trim():
    # Cubic Hermite interpolation keeps the tangent continuous between sections.
    z = np.linspace(-21.95,-7.05,113)[:,None]
    idx = (z[:,0]+22).astype(int)
    t = z+22-idx[:,None]
    slope = np.gradient(TABLE,axis=0)
    sections = (1-smooth(t))*TABLE[idx]+smooth(t)*TABLE[idx+1]+t*(1-t)*((1-t)*slope[idx]-t*slope[idx+1])
    xo,fo,fs,fx,fy,bo,bs,bx,by = [c[:,None] for c in sections.T]
    # Sample the quarter ellipses more densely at the outside tangent.
    d = np.r_[np.linspace(0,1,16)**2*1.44,np.arange(1.6,16.5,.16)]
    x = xo-d
    def blend(r):
        return 1-np.sqrt(1-np.maximum(1-d/r,0)**2)
    front = fo-fs*d+fy*blend(fx)
    back = bo-bs*d-by*blend(bx)
    # Remove the tool gradually before each transition to the original shell.
    w = smooth((z+21.84)/1.18)*smooth((-z-7.3)/2.9)
    front -= 6*(1-w*smooth((x-52.0)/3.3))
    back += 6*(1-w*smooth((x-50.0)/4.2))

    # Join consecutive closed sections and cap each end of the loft.
    def ring(y):
        return np.stack((x,y,np.broadcast_to(z,x.shape)),axis=-1)
    rings = np.concatenate([ring(front)[:,::-1],ring(back)],axis=1)
    n,k,_ = rings.shape
    pts = np.r_[rings.reshape(-1,3),rings[[0,-1]].mean(axis=1)]
    i = np.arange((n-1)*k)
    j = i + 1 - ((i+1)%k==0)*k
    tris=np.vstack([np.c_[i,j,j+k], np.c_[i,j+k,i+k],
                    np.c_[j[:k],i[:k],np.full(k,n*k)],
                    np.c_[i[-k:]+k,j[-k:]+k,np.full(k,n*k+1)]])
    envelope = Manifold(Mesh64(pts,tris.astype(np.uint64)))
    assert envelope.volume()>0
    cut = (BOX(51,74,-2,12.6,-21.91,-7.09)-envelope).simplify(.001)
    return cut + cut.mirror((1,0,0))

