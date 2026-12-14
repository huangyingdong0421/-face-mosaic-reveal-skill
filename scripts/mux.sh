#!/bin/bash
# 步骤 7：把 30 段视频拼起来，音频直接用参考视频的 AAC（不重编码）
# 已核对：这条命令得到的视频流 md5 和最终成品完全一致
cd /workspace/mosaic2/v2
for i in $(seq 0 29); do printf "file 'chunks/c%03d.mp4'\n" $i; done > concat_list.txt
ffmpeg -y -f concat -safe 0 -i concat_list.txt -i /workspace/mosaic_ref/ref.mp4 \
  -map 0:v -map 1:a -c copy -t 15 -movflags +faststart ../猫咖拼脸_v2_同款_2160x2160_60fps.mp4
# 4320×4320 静帧：把 8640 主图缩小（cv2.INTER_AREA），已核对一致
python3 - <<'PY'
import cv2, numpy as np
m = np.load('/workspace/mosaic2/v2/master8640.npy')
r = cv2.resize(m, (4320, 4320), interpolation=cv2.INTER_AREA)
cv2.imwrite('/workspace/mosaic2/猫咖成品_v2_4320.png', cv2.cvtColor(r, cv2.COLOR_RGB2BGR))
PY
