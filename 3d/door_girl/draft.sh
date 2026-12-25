# draft.sh : grade 4 ways in parallel, then encode 12 fps draft
for k in 0 1 2 3; do OMP_NUM_THREADS=1 ../b3d/v/bin/python post.py A PD $((k*2)) 1032 8 .6667 & done; wait
ffmpeg -v error -y -framerate 12 -pattern_type glob -i 'PD/*.png' -i mix.wav -af "volume=3.5dB,aresample=192000,alimiter=limit=0.76:level=false:attack=1:release=60,aresample=48000" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart DOORMAN_EP1_DRAFT_v4.mp4
