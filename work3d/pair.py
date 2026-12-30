import bpy,os,numpy as np
def L(p):
    im=bpy.data.images.load(os.path.abspath(p)); im.colorspace_settings.name="Non-Color"; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)
a,b=L("../Claypin/godot/assets/lobby.jpg"),L("../Claypin/godot/assets/server_room.jpg")
for n,x in (("lobby",a),("server",b)): print("CMP",n,(x[...,:3].mean((0,1))*255).round(),(x[...,:3].std((0,1))*255).round())
o=np.concatenate([b,a],0); im=bpy.data.images.new("p",o.shape[1],o.shape[0]); im.colorspace_settings.name="Non-Color"; im.pixels.foreach_set(o.ravel()); im.scale(o.shape[1]//2,o.shape[0]//2); im.filepath_raw=os.path.abspath("out/pair.png"); im.file_format="PNG"; im.save()
