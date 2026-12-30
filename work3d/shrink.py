import bpy,os
im=bpy.data.images.load(os.path.abspath("../Claypin/assets/source/office_lobby_bg_level_1_mvp.png")); im.scale(1788,592)
im.filepath_raw=os.path.abspath("out/lobby.jpg"); im.file_format="JPEG"; im.save(quality=85)
