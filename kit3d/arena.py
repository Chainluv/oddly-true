"""Basketball arena: a generic player mid-jump, backlit. No likeness, number or logo."""
from set3d import *
dark_room(); glow_wall(-.2,27,5.5,17,power=2.2); floor((.3,.15,.05),.32); W_=paint('line',(.7,.65,.55),.3)
box(W_,-8,8,3.0,3.06,0,.004); box(W_,-2.45,-2.39,3,9,0,.004); box(W_,2.39,2.45,3,9,0,.004)
box(paint('board',(.55,.55,.55),.15),-.1,1.7,8.0,8.05,2.9,3.95); box(METAL,.75,.85,8.1,8.3,0,3.6)
rim=paint('rim',(.8,.16,.02),.3)
bpy.ops.mesh.primitive_torus_add(major_radius=.23,minor_radius=.012,location=(.8,7.7,3.05)); bpy.context.object.data.materials.append(rim)
figure(-.35,6.2,'jump',1.98); bpy.ops.mesh.primitive_uv_sphere_add(radius=.12,location=(.04,6.14,3.02),segments=32,ring_count=16); bpy.ops.object.shade_smooth(); bpy.context.object.data.materials.append(paint('ball',(.55,.17,.04),.6))
glow=paint('bulb',(1,.85,.6),.5,30)
for i in range(-4,5): box(glow,i*1.7-.35,i*1.7+.35,24,24.1,8.4,8.65)
crowd()
for sx in(-1,1): lamp((sx*4,12,7),(-.3,6,1.5),1500,(1,.72,.42),cone=40)
lamp((-3,2,3.5),(-.3,6,2),110,(.55,.65,1),2)
shoot((.45,1.9,.75),(.2,2.7,.85),yaw=(2,1),seconds=4,shift=.42)
