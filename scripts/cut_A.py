# 步骤 1：从 A.jpg 裁出 700×700（1:1，不缩放），再用 rembg u2net_human_seg 抠图
# 已核对：输出与 A_cut.png 逐像素一致
# 运行：/workspace/venv-rembg/bin/python cut_A.py   （需要 rembg + onnxruntime）
from PIL import Image
from rembg import new_session, remove
a = Image.open('/workspace/mosaic2/A.jpg').convert('RGB')
crop = a.crop((430, 20, 430 + 700, 20 + 700))   # A.jpg[20:720, 430:1130]
crop.save('/workspace/mosaic2/A_crop.jpg', quality=95)
remove(crop, session=new_session('u2net_human_seg')).save('/workspace/mosaic2/A_cut.png')
