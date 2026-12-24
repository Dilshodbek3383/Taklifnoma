#!/bin/bash
# Video vositalarini ~/skill-libs ga o'rnatadi (qayta ishga tushirsa bo'ladi). Versiyalar qotirilgan.
set -e
L=${SKILL_LIBS:-$HOME/skill-libs}; mkdir -p "$L"; cd "$L"
get(){ [ -f "$1/.ok" ] && return; rm -rf "$1"; git init -q "$1"; git -C "$1" fetch -q --depth 1 "https://github.com/$2" "$3"; git -C "$1" checkout -q FETCH_HEAD; touch "$1/.ok"; }
get video-shotcraft Vincentwei1021/video-shotcraft 91678a4e27c034be1143b043f92bb5b7b56951ed & a=$!
get pixelfx patch-gg/pixelfx 5294518ce7c72e48b6100a744596e0acf57f2826 & b=$!
[ -x py/bin/python ] || python3 -m venv py
py/bin/pip -q install rapier3d==0.36.1 librosa==1.1.0
if ! [ -x manim/bin/manim ]; then
  pkg-config --exists pangocairo || { apt-get update -q; apt-get install -y -q libpango1.0-dev libcairo2-dev pkg-config; } >/dev/null
  python3 -m venv manim; manim/bin/pip -q install manim==0.22.1
fi
# MakeHuman: haqiqiydek odamlar (tana, teri, soch, kiyim, skelet)
if ! [ -d mh/x ]; then
  mkdir -p mh; curl -sf -o mh/d.deb http://archive.ubuntu.com/ubuntu/pool/universe/m/makehuman/makehuman-data_1.1.1-1_all.deb; dpkg -x mh/d.deb mh/x; rm mh/d.deb
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/makehumancommunity/makehuman mh/src; git -C mh/src sparse-checkout set makehuman/data/targets
fi
wait $a; wait $b
echo "Tayyor: $L (lemo-opuscar o'z skilli orqali yuklanadi)"
