---
name: elara-video
description: Elara Remix YouTube kanali uchun video, klip, Short yoki vizual tayyorlash. Foydalanuvchi "video tayyorla", "klip qil", "short qil", "Elara" yoki yangi phonk/remix qo'shiq uchun video desa, albatta shu skillni ishlating. Uslub - Blender (bpy) 3D neon shahar.
---
# Elara Remix: video uslubi

Foydalanuvchi 3D sinov klipini (`Elara_3D_Test.mp4`) tasdiqlagan: har bir yangi video shu uslubda qilinadi.
U bilan o'zbekcha, qisqa va aniq gaplashing. Video ichidagi barcha matn, sarlavha va so'zlar INGLIZCHA (auditoriya asosan AQSh).

## Uslub
- Tungi neon shahar (pushti, moviy, binafsha), yomg'ir, ho'l asfaltda akslar, tuman, neon nur (bloom), gorizontal nur chiziqlari.
- Binafsharang sport mashina, ostida moviy neon, tutunli drift; motion blur, kino kamerasi.
- Elara: uzun jigarrang soch, uzun qora palto, 3D'da orqadan yoki uzoqdan. 3D yuz ishonarli chiqmaydi: yuz kerak bo'lsa portret kadrlardan foydalaning, lekin portret qotib turmasin.
- Musiqa: phonk / remix. Sahna almashishi va drift musiqaning drop qismiga tushsin. Oxirida neon sarlavha + "ELARA REMIX".
- Bachkana uslub va til o'rgatadigan Shorts QILINMAYDI. Boshqalarning ohangi yoki asari ko'chirilmaydi.

## Har safar topshiriladigan narsa
- Asosiy video 2-3 daqiqa, 1920x1080, va unga mos 3 ta vertikal Short (1080x1920).
- YouTube uchun inglizcha sarlavha, tavsif, teglar (namuna: `YOUTUBE_UPLOAD.md`).
- Har videoda sahnalar yangi bo'lsin (kamera, joy, harakat); sinov klipini takrorlamang.
- To'liq 3D juda sekin: 30-40 soniya 3D sahna (drop/drift joylari) + portret va boshqa kadrlar aralash.

## Qanday ishlanadi
Skriptlar: `3d/scene.py` (Blender sahnasi, uchta kadrlash) va `3d/post.py` (tuman, bloom, yomg'ir, rang, sarlavha). Yangi klip uchun nusxa olib moslang.

    python3.13 -m venv v && v/bin/pip install bpy==5.3.1 numpy scipy pillow OpenEXR
    v/bin/python scene.py R 1280 720 14 0 230 2     # OUT W H SAMPLES f0 f1 step
    v/bin/python post.py R P 0 230                  # IN OUT f0 f1 [step] -> 1920x1080 PNG
    ffmpeg -framerate 24 -i P/p%04d.png -i a.wav -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart out.mp4

- Shrift: `/usr/share/fonts/opentype/inter/` (Inter) kerak.
- Tartib: bir nechta sinov kadr -> past sifatli animatik -> to'liq render.
- Renderni fonda 2 ta jarayonda (juft/toq kadrlar) yuriting. 4 yadroli CPU'da kadriga ~34 s (24 fps'da 10 s video ~2 soat). Fon vazifasi 2 soatda to'xtaydi: o'sha buyruqni qayta bering, tayyor kadrlar o'tkazib yuboriladi (oxirgi 2 kadrni o'chirib qayta render qiling).
- Yakunda kadrlar jadvali, davomiylik va ovozni tekshiring, foydalanuvchiga render vaqtini oldindan ayting.
- 100 MB dan katta fayl GitHub'ga sig'maydi.
