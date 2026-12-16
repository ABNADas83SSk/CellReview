import numpy as np,glob,re,sys
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from skimage import morphology as m,segmentation as seg,measure
import pandas as pd
import io,base64,json
if len(sys.argv)!=5:
    raise SystemExit("Usage: python prepare.py membrane.tif signal.tif um_per_pixel result.cell.json")
def read(path):
    with Image.open(path) as im:
        if im.size!=(1024,1024) or im.mode!='L' or getattr(im,'n_frames',1)!=1:
            raise ValueError("Expected one 1024 x 1024 grayscale 8-bit plane")
        return np.array(im)
f,g=map(read,sys.argv[1:3])
u=float(sys.argv[3])
if not 0<u<100: raise ValueError("Check pixel size")
z=np.log(4+nd.gaussian_filter(f.astype(float),1.25))
lab=seg.watershed(z,nd.label(m.h_minima(z,.36))[0])
out=np.zeros_like(lab)
rows=[]
for r in measure.regionprops(lab):
 y,x,Y,X=r.bbox
 if min(y,x,1024-Y,1024-X)==0 or not 100<=r.area<=5000 or r.solidity<.81:continue
 sl=np.s_[y-1:Y+1,x-1:X+1]
 c=lab[sl]==r.label
 d=nd.distance_transform_edt(c)
 pm=c&(d<=2)
 inside=d>3
 if inside.sum()<25:continue
 F=f[sl]; G=g[sl]
 edge=(F[pm].mean()+1)/(F[inside].mean()+1)
 if edge<1.65 or F[pm].mean()<9:continue
 if np.percentile(F[pm],15)<max(5,1.05*F[inside].mean()) or F[inside].mean()<1.5 or r.solidity<.87:continue
 rows.append((r,sl,c,pm,inside,edge))
print(len(rows))

if not 0<len(rows)<1000: raise ValueError("Expected 1 to 999 cells. Check staining and scale.")
data=[]
for i,(r,sl,c,pm,inside,edge) in enumerate(rows,1):
 y,x=r.centroid
 out[sl][c]=i
 flags=[]
 if edge<2.1:flags.append('contrast')
 if (f[sl][pm]==255).any():flags.append('sat')
 if r.solidity<.92:flags.append('shape')
 if y<180:flags.append('tip')
 if inside.sum()<70:flags.append('small')
 record=dict(ID=i,QC='|'.join(flags) or 'pass',X_px=x,Y_px=y,Area_um2=r.area*u*u,Major_um=r.axis_major_length*u,Minor_um=r.axis_minor_length*u,Aspect=r.axis_major_length/r.axis_minor_length,Perimeter_um=r.perimeter_crofton*u,Solidity=r.solidity,Cell_px=r.area,PM_px=pm.sum(),Interior_px=inside.sum())
 for name,v in [('Ch1',g[sl]),('FM',f[sl])]:
  for k,mask in [('PM',pm),('Interior',inside),('Cell',c)]:
   vals=v[mask]
   record[name+'_'+k+'_mean']=vals.mean()
   record[name+'_'+k+'_median']=np.median(vals)
   record[name+'_'+k+'_sum']=vals.sum()
  record[name+'_PM_over_Interior']=v[pm].mean()/v[inside].mean() if v[inside].mean()>0 else np.nan
 data.append(record)
df=pd.DataFrame(data)

l=out.astype(int)
f=f.astype(float)
A=np.bincount(l.ravel())
scores=[]
for sigma in [1.,1.25,1.5]:
 z=np.log(4+nd.gaussian_filter(f,sigma))
 for h in [.28,.36,.44]:
  if sigma==1.25 and h==.36:continue
  w=seg.watershed(z,nd.label(m.h_minima(z,h))[0])
  B=np.bincount(w.ravel())
  cross=np.bincount((l*len(B)+w).ravel(),minlength=len(A)*len(B)).reshape(-1,len(B))
  scores.append((cross/(A[:,None]+B-cross)).max(1)[1:])
df['Stability']=np.mean(scores,axis=0)
smooth=nd.gaussian_filter(f,1)
cov=[]
for i,sl in enumerate(nd.find_objects(l),1):
 c=l[sl]==i
 rim=c&~nd.binary_erosion(c)
 cov.append((smooth[sl][rim]>1.5*df.FM_Interior_mean[i-1]+2).mean())
df['Coverage']=cov
df['Contrast']=((df.FM_PM_mean+1)/(df.FM_Interior_mean+1)-1.5).div(1.5).clip(0,1)
df['Score']=(100*(.55*df.Stability+.30*df.Coverage+.15*df.Contrast)).round(1)

def uri(a):
    b=io.BytesIO()
    Image.fromarray(a.astype('uint8')).save(b,format='PNG')
    return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
y,x=np.nonzero(l)
centers=[]
for j in range(0,1024,40):
    xs=np.where((f[j:j+40]>10).sum(0)>6)[0]
    if len(xs)>30:centers.append((j+20,np.mean(np.percentile(xs,[1,99]))))
if len(centers)<4:raise ValueError("Insufficient FM contrast to estimate root axis")
axis=np.polyfit(*np.array(centers).T,2).tolist()
with open(sys.argv[4],'x') as file:
    json.dump(dict(cells=json.loads(df.to_json(orient="records")),images=[uri(np.stack([f,g,l%256],2)),uri(l//256)],pixel=u,axis=axis),file)
