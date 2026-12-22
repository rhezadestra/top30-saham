import numpy as np,json;from PIL import Image;from pyoidn.denoise import denoise
K=[]
for t in 'nds':
    a=np.ascontiguousarray(np.load(f'out2/lm_{t}.npy').astype('f4'));a=np.nan_to_num(a);d=denoise(a,hdr=True,filter_type='RTLightmap');k=float(np.percentile(d,99.7))*1.15;K.append(k);Image.fromarray((np.sqrt(np.clip(d/k,0,1))*255+.5).astype('uint8')).save(f'out2/lm_{t}.jpg',quality=93,subsampling=0);print(t,k,d.mean())
json.dump(K,open('out2/lm.json','w'))
