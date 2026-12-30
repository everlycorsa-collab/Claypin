import bpy,os,numpy as np
im=bpy.data.images.load(os.path.abspath("../Claypin/assets/source/office_lobby_bg_level_1_mvp.png")); im.colorspace_settings.name="Non-Color"
w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; print("SIZE",w,h)
def cut(n,x0,y0,x1,y1):
    c=a[y0:y1,x0:x1][::-1]; o=bpy.data.images.new(n,x1-x0,y1-y0); o.colorspace_settings.name="Non-Color"; o.pixels.foreach_set(c.copy().ravel()); o.filepath_raw=os.path.abspath("out/%s.png"%n); o.file_format="PNG"; o.save()
cut("o1",1250,250,2250,1100); cut("o2",40,250,1050,1130)
