import bpy,sys,os,numpy as np
a=sys.argv[sys.argv.index("--")+1:]
def L(p,w,h):
    im=bpy.data.images.load(os.path.abspath(p)); im.colorspace_settings.name="Non-Color"; im.scale(w,h); x=np.empty(w*h*4,np.float32); im.pixels.foreach_get(x); return x.reshape(h,w,4)
t=[L(p,1000,563 if 'shots' in p else 455) for p in a[1:]]
t=[np.pad(x,((563-x.shape[0],0),(0,0),(0,0))) for x in t]
rows=[np.concatenate(t[i:i+2],1) for i in range(0,len(t),2)][::-1]
o=np.concatenate(rows,0); im=bpy.data.images.new("o",o.shape[1],o.shape[0]); im.colorspace_settings.name="Non-Color"; o[...,3]=1; im.pixels.foreach_set(o.ravel()); im.filepath_raw=os.path.abspath(a[0]); im.file_format="PNG"; im.save()
