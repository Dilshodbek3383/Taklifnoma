FPS=24
SH=dict(city=(0,4.6),lake=(4.6,7.4),bolt=(7.4,11.2),plaza=(11.2,16.4),store=(16.4,22.0),fridge=(22.0,23.3),lift=(23.3,24.7),vault=(24.7,28.0),laugh=(28.0,31.2),gate=(31.2,38.0),dark=(38.0,40.3),splash=(40.3,41.9),eyes=(41.9,45.6),title=(45.6,48.4))
F=lambda s:range(round(SH[s][0]*FPS),round(SH[s][1]*FPS))
