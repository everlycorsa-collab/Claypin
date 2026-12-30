import bpy,sys,os,numpy as np
def L(f):
    im=bpy.data.images.load(os.path.abspath(f)); im.colorspace_settings.name="Non-Color"; w,h=im.size; a=np.empty(w*h*4,np.float32); im.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1,:,:3]
def show(n,a,boxes):
    h,w=a.shape[:2]
    for k,(x0,y0,x1,y1) in boxes.items():
        p=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]; print("TONE",n,k,(p.mean((0,1))*255).round(),"std",(p.mean(2).std()*255).round(1))
show("ref",L("style_ref.jpg"),dict(wall_mid=(.62,.22,.625,.45),wall_shelf=(.23,.08,.35,.25),wall_right=(.765,.22,.87,.38),wall_left=(.05,.05,.19,.22),post=(.204,.1,.212,.6),floor=(.3,.89,.55,.93)))
show("mine",L("out/pair_draft.png")[:592],dict(wall_shelf=(.23,.2,.34,.3),wall_right=(.76,.22,.86,.4),wall_left=(.02,.07,.1,.2),post=(.2,.1,.208,.6),floor=(.3,.87,.55,.9)))
