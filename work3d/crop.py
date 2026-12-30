import bpy,os,numpy as np
im=bpy.data.images.load(os.path.abspath(os.environ["SRC"])); im.colorspace_settings.name="Non-Color"
w,h=im.size; p=np.empty(w*h*4,np.float32); im.pixels.foreach_get(p); p=p.reshape(h,w,4)[::-1]
def cut(n,x0,y0,x1,y1,k):
    c=p[y0:y1,x0:x1].repeat(k,0).repeat(k,1)[::-1]; o=bpy.data.images.new(n,c.shape[1],c.shape[0]); o.colorspace_settings.name="Non-Color"
    o.pixels.foreach_set(c.ravel()); o.filepath_raw=os.path.abspath("out/"+n+".png"); o.file_format="PNG"; o.save()
cut("f1",2200,240,3300,1080,1)
