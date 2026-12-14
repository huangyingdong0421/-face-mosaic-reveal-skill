# 步骤 2：B 图去背景，用 rembg isnet-general-use（v1 用的是 u2net，边缘和尾巴会丢）
# 已核对：输出与 v2/B_cut_isnet-general-use.png 一致
from PIL import Image
from rembg import new_session, remove
b = Image.open('/workspace/mosaic2/B.png').convert('RGB')
remove(b, session=new_session('isnet-general-use')).save('/workspace/mosaic2/v2/B_cut_isnet-general-use.png')
