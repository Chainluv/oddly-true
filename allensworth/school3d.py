"""Allensworth big moment: the same 1908 town as kit3d/town_1908.py, camera pushing toward the schoolhouse."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "kit3d"))
from set3d import *
house(-9.6,19,LEFT); house(-10,31,LEFT,7,9,wall=4,front=True); house(-9.7,43,LEFT,wall=2,two=True); house(-10,56,LEFT,wall=1); house(-10,70,LEFT,wall=3)
house(9.8,21.5,RIGHT,7.5,9,wall=1,front=True,two=True); house(9.6,34,RIGHT,wall=2); house(10,46,RIGHT,two=True); house(10,60,RIGHT,wall=4); house(10,76,RIGHT,wall=3)
house(-3.2,92,0,9,13,4.6,3.4,porch=False,tower=True)      # schoolhouse
water_tower(-16,50); street(); fences(); poles(); grass()
tree(-17,37,8); tree(15,28.5,7); tree(-15,64,9); tree(-18,86,10); tree(12,88,9)
figure(-1.2,78,'walk',1.7); figure(1.4,74,'stand',1.75,hat=True); figure(-2.4,83,'walk',1.2)
light('golden')
shoot((1.2,58,2.0),(.2,68,2.6),yaw=(4,1),seconds=7.9,shift=.16)
