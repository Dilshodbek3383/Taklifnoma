FPS=24
SH=dict(city=(0,3.7),lake=(3.7,5.9),bolt=(5.9,9.1),plaza=(9.1,13.8),store=(13.8,15.7),face=(15.7,18.7),fridge=(18.7,19.85),lift=(19.85,21.1),vault=(21.1,24.0),laugh=(24.0,26.9),gate=(26.9,33.1),dark=(33.1,35.3),splash=(35.3,36.9),eyes=(36.9,40.4),title=(40.4,43.0))
F=lambda s:range(round(SH[s][0]*FPS),round(SH[s][1]*FPS))
