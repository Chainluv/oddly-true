"""Small western / farm town, about 1880-1920. python3 town_1908.py renders/town draft|final|still [golden|overcast|night]"""
import sys
from set3d import *
house(-9.6,19,LEFT); house(-10,31,LEFT,7,9,wall=4,front=True); house(-9.7,43,LEFT,wall=2,two=True); house(-10,56,LEFT,wall=1); house(-10,70,LEFT,wall=3)
house(9.8,21.5,RIGHT,7.5,9,wall=1,front=True,two=True); house(9.6,34,RIGHT,wall=2); house(10,46,RIGHT,two=True); house(10,60,RIGHT,wall=4); house(10,76,RIGHT,wall=3)
house(-3.2,92,0,9,13,4.6,3.4,porch=False,tower=True)      # schoolhouse at the end of the road
water_tower(-16,50); street(); fences(); poles(); grass()
tree(-17,37,8); tree(15,28.5,7); tree(-15,64,9); tree(-18,86,10); tree(12,88,9)
light((sys.argv+['golden'])[3] if len(sys.argv)>3 else 'golden')
shoot((-.55,1,2.35),(-.2,6.5,2.7),yaw=(-1.2,-.4),seconds=6.1)
