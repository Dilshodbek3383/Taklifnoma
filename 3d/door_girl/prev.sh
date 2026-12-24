P=/tmp/claude-0/s/988046823781/scratchpad/b3d/v/bin/python
$P $1.py T ${3:-720} ${4:-960} ${5:-24} 0 1 2>&1 | grep -vE "CUEW|Fra:|render  |cycles" | tail -12
$P -c "
import OpenEXR,numpy as np;from PIL import Image
P={p.name():p.channels for p in OpenEXR.File('T/$2.exr').parts};x=np.asarray(P['ViewLayer.Combined']['ViewLayer.Combined'].pixels)[...,:3];Image.fromarray((np.clip(x/(x+.6)*1.25,0,1)**(1/2.2)*255).astype('uint8')).save('T/$2.png')"
