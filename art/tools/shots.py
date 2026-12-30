import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; W,H=1280,719; n=len(a)-1; r=-(-n//2)
o=np.ones((r*H,2*W,4),np.float32)
for i,f in enumerate(a[1:]):
    im=bpy.data.images.load(f); im.colorspace_settings.name="Non-Color"; p=np.empty(W*H*4,np.float32); im.pixels.foreach_get(p)
    y=(r-1-i//2)*H; x=(i%2)*W; o[y:y+H,x:x+W]=p.reshape(H,W,4)
im=bpy.data.images.new("s",2*W,r*H); im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(o.ravel()); im.filepath_raw=a[0]; im.file_format="PNG"; im.save()
