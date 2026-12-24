---
name: elara-video
description: Elara Remix YouTube kanali uchun video, klip, Short yoki vizual tayyorlash. Foydalanuvchi "video tayyorla", "klip qil", "short qil", "Elara" yoki yangi phonk/remix qo'shiq uchun video desa, albatta shu skillni ishlating. Uslub - Blender (bpy) bilan haqiqiydek, kinodagidek 3D dizayn va animatsiya; joy va mavzu har safar qo'shiqqa qarab tanlanadi.
---
# Elara Remix: video uslubi

Foydalanuvchi 3D sinov klipini (`Elara_3D_Test.mp4`) tasdiqlagan: har bir yangi video shu uslubda qilinadi.
U bilan o'zbekcha, qisqa va aniq gaplashing. Video ichidagi barcha matn, sarlavha va so'zlar INGLIZCHA (auditoriya asosan AQSh).

## Uslub
Foydalanuvchiga yoqqani - videoning HAQIQIYDEK chiqqani: 3D dizayn va animatsiya sifati. Yomg'ir, ho'l asfalt, neon shahar va mashina SHART EMAS, ular faqat sinov klipining mavzusi edi.
- Joy, vaqt, ob-havo, rang va harakatni har safar qo'shiqning mavzusi va kayfiyatiga qarab tanlang (masalan: cho'l, tog' yo'li, dengiz bo'yi, kosmos, qorli o'rmon, sahna). Bir xil shaharni takrorlamang.
- Doim saqlanadigan sifat: Cycles render, haqiqiydek materiallar va akslar, kinodagidek yorug'lik, chuqurlik (tuman/havo), motion blur, silliq kino kamerasi, jonli harakat, bloom, rang berish, yengil grain.
- Elara: uzun jigarrang soch; kiyimi sahnaga mos. 3D'da orqadan yoki uzoqdan. 3D yuz ishonarli chiqmaydi: yuz kerak bo'lsa portret kadrlardan foydalaning, lekin portret qotib turmasin.
- Musiqa: phonk / remix. Sahna almashishi va eng kuchli harakat musiqaning drop qismiga tushsin. Oxirida sarlavha + "ELARA REMIX".
- Bachkana uslub va til o'rgatadigan Shorts QILINMAYDI. Boshqalarning ohangi yoki asari ko'chirilmaydi.

## Har safar topshiriladigan narsa
- Asosiy video 2-3 daqiqa, 1920x1080, va unga mos 3 ta vertikal Short (1080x1920).
- YouTube uchun inglizcha sarlavha, tavsif, teglar (namuna: `YOUTUBE_UPLOAD.md`).
- Har videoda sahnalar yangi bo'lsin (kamera, joy, harakat); sinov klipini takrorlamang.
- To'liq 3D juda sekin: 30-40 soniya 3D sahna (drop va eng kuchli joylar) + portret va boshqa kadrlar aralash.

## Qanday ishlanadi
Skriptlar: `3d/scene.py` (Blender sahnasi, uchta kadrlash) va `3d/post.py` (tuman, bloom, yomg'ir, rang, sarlavha). Bu sinov klipining sahnasi: yangi klip uchun usullarini (material, yorug'lik, motion blur, post) oling, sahnaning o'zini yangidan quring.

    python3.13 -m venv v && v/bin/pip install bpy==5.3.1 numpy scipy pillow OpenEXR
    v/bin/python scene.py R 1280 720 14 0 230 2     # OUT W H SAMPLES f0 f1 step
    v/bin/python post.py R P 0 230                  # IN OUT f0 f1 [step] -> 1920x1080 PNG
    ffmpeg -framerate 24 -i P/p%04d.png -i a.wav -c:v libx264 -preset slow -crf 21 -pix_fmt yuv420p -c:a aac -b:a 320k -shortest -movflags +faststart out.mp4

- Shrift: `/usr/share/fonts/opentype/inter/` (Inter) kerak.
- Tartib: bir nechta sinov kadr -> past sifatli animatik -> to'liq render.
- Renderni fonda 2 ta jarayonda (juft/toq kadrlar) yuriting. 4 yadroli CPU'da kadriga ~34 s (24 fps'da 10 s video ~2 soat). Fon vazifasi 2 soatda to'xtaydi: o'sha buyruqni qayta bering, tayyor kadrlar o'tkazib yuboriladi (oxirgi 2 kadrni o'chirib qayta render qiling).
- Yakunda kadrlar jadvali, davomiylik va ovozni tekshiring, foydalanuvchiga render vaqtini oldindan ayting.
- 100 MB dan katta fayl GitHub'ga sig'maydi.

## Qo'shimcha skillar (foydalanuvchi har safar ishlatishni so'ragan)
Avval `bash 3d/tools/setup.sh` (bir necha daqiqa, kutubxonalar `~/skill-libs` ga tushadi). Har videoda quyidagilarni ko'rib chiqing va sahnaga yaraydiganini ishlating:
- **Blender** (`blender-car-film`, `blender-forest`, `blender-film` skillari): haqiqiy model, tekstura va HDRI (Poly Haven, CC0), o'rmon/yo'l, mashina rigi. Asosiy asos shu. Yuklash `api.polyhaven.com` va `dl.polyhaven.org` ga ruxsat talab qiladi.
- **Rapier** (`~/skill-libs/py/bin/python`, `rapier3d`): urilish, sochilish, qulash. Namuna: `3d/tools/rapier_test.py`. Holatlarni kadrma-kadr yozib, bpy'da keyframe qiling.
- **video-shotcraft**: kamera harakati, ritm, o'tish va yozuv kartalari. Remotion renderi: `--browser-executable=<chrome-headless-shell>`.
- **librosa** (o'sha venv): qo'shiqli klipda zarblarni topib, kesish va kuchli harakatni zarbga qo'yish.
- **Manim** (`~/skill-libs/manim/bin/manim`): grafik, raqam, HUD kerak bo'lganda.
- **pixelfx**, **lemo-opuscar**: piksel effektlari va film uslublari. Haqiqiydek sahnani buzadigan joyda qo'ymang; intro, o'tish, tush/xotira yoki maxsus uslubli videoda ishlating.
- Boshqa odamning yuzi, musiqasi yoki asari bu vositalar bilan ham ko'chirilmaydi. ElevenLabs talab qiladigan skriptlar o'rniga `3d/while_they_sleep/audio.py` va `vo.py`.
- **Odamlar**: `3d/door_girl/mh.py` (MakeHuman, bepul): Elara (qizil kurtka, jinsi, uzun jigarrang soch), turli olomon, skelet bilan poza. Eski `make_elara` o'rniga doim shuni ishlating.
- **Haqiqiydek joylar**: `3d/door_girl/kit.py` + `3d/tools/ph.py` (Poly Haven model, tekstura, osmon).
