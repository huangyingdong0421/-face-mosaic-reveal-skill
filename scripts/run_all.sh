#!/bin/bash
# 完整流程。脚本里路径写死在 /workspace/mosaic2 和 /workspace/mosaic2/v2，按这个目录结构放：
#   /workspace/mosaic2/A.jpg  /workspace/mosaic2/B.png   你的 A、B 两张图
#   /workspace/mosaic_ref/ref.mp4                        参考视频（只取它的音频）
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
PY=/workspace/venv-rembg/bin/python
mkdir -p /workspace/mosaic2/v2
cp "$HERE"/*.py "$HERE"/mux.sh /workspace/mosaic2/v2/
cd /workspace/mosaic2/v2
$PY cut_A.py         # A 裁切 + 抠图
$PY cut_B.py         # B 去背景
python3 prepB.py     # B 缩放进 2160 画布 -> Bfit_*.npy
python3 layout2.py   # 排 10000 个位置 -> layout_raw.pkl / target.npy
python3 tint2.py     # 每张小图调色 + 误差回灌 10 轮 -> tiles_v2.pkl / master8640.npy / final2160.png
python3 vid2.py 8    # 8 进程渲染 900 帧（30 段 × 30 帧）-> chunks/
bash mux.sh          # 拼接 + 配音频 + 导出 4320 静帧
