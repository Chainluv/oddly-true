"""Old meets new: a 1920s sedan and a modern coupe under studio light."""
from set3d import *
dark_room((.03,.022,.016)); glow_wall(0,20,2.5,11,power=.7); floor((.03,.025,.022),.38)
car(-1.35,8.2,-.45,(.02,.035,.05),'vintage'); car(1.35,6.0,.5,(.45,.02,.015),'modern'); figure(.1,9.6,'stand',hat=True)
lamp((0,7.5,5),(0,7,0),700,(1,.8,.6),4); lamp((-5,5,2.5),(0,7,.8),350,(1,.6,.3),2); lamp((5,11,3),(0,7,1),900,(1,.7,.4),2); shoot((0,-1.5,1.7),(0,0,1.5),seconds=4,shift=.08)
