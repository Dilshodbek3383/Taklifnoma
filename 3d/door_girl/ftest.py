import sys,os; sys.argv=['x','FT','360','640','20','0','1']; os.environ['SHOT']='face'
import tl; tl.F=lambda n:[]
src=open('s_store.py').read(); exec(compile(src,'s_store.py','exec'))
import kit
for n,t in (('a',.2),('c',1.9)):
    sc.frame_set(0); pose(tl.SH['face'][0]+t); sc.render.filepath=f'FT/{n}.exr'; bpy.ops.render.render(write_still=True)
