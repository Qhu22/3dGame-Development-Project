import sys,os,math
S=os.environ['VSCRATCH']; sys.path.insert(0,os.path.join(S,'pylib'))
import numpy as np
M=os.path.join(S,'map'); DL=os.path.join(S,'dl')
N=4096; CELL=21.4375; HALF=N*CELL/2; LON0=7.0; MERC0=66.8; MPD=1125.0
def merc(lat): return np.degrees(np.log(np.tan(np.pi/4+np.radians(lat)/2)))
def imerc(m): return np.degrees(2*np.arctan(np.exp(np.radians(m)))-np.pi/2)
def ll2w(lon,lat): return (np.asarray(lon)-LON0)*MPD,(merc(np.asarray(lat))-MERC0)*MPD
def w2ll(x,z): return np.asarray(x)/MPD+LON0, imerc(np.asarray(z)/MPD+MERC0)
def w2g(x,z): return (np.asarray(x)+HALF)/CELL-0.5,(np.asarray(z)+HALF)/CELL-0.5   # column,row (row 0 = south)
def g2w(c,r): return (np.asarray(c)+0.5)*CELL-HALF,(np.asarray(r)+0.5)*CELL-HALF
