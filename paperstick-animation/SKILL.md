---
name: paperstick-animation
description: 用「纸上火柴人 V1.4」制作纯黑白钢笔线稿火柴人动画、角色动作和分镜试帧。适用于用户提到 PaperStick、沿用《十字军》《哈丁之战》或《黑斯廷斯战役》的画风、白纸黑线长腿火柴人，或提供这套系列动画的新剧本时。用二维高斯泼溅逐帧绘制单线、毛边、自然收锋和偶尔越线或留白的交点，可输出一位 PNG、兼容 MP4 和无损母版。
---

# 纸上火柴人 V1.4

接到剧本后，直接编排镜头、写新剧集、渲染和检查。用户只要风格分析或试帧时，按要求缩小交付范围。用户指定的剧情、片长、画幅和声音优先。

以《黑斯廷斯战役》最后确认的单线版为准。下图右栏是目标笔法，上排为马鞍处的线头，下排为马颈旁的留白。

![前后景交点局部对比](references/junctions.png)

## 固定画法

- 纸面纯白，笔画纯黑。所有物体靠轮廓、少量内线、短排线和留白辨认。白色蒙版遮住后方线条。眼睛、铆钉、关节可点墨。禁用灰底、成片黑影、灰阶明暗、半透明烟和渐变转场。
- 每条轮廓只走一笔，行笔果断，轻重随提按变化，收锋要尖。删掉沿主线平行跟随的装饰细线。盔甲接缝、缰绳等有实际含义的结构线可以保留。
- 保留明显毛边。由固定纸纹影响墨迹边缘，线条中轴稳定。不要让整条线左右抖动、逐帧抽噪声或把白纸铺成灰底。角色静止时笔迹也静止。
- 转角可以早收或越过。前后景交接时，挑少数山坡线、远矛等用 `rear=True`，让它们在马鞍、盾缘等白色遮挡处偶尔多走一截或提前收笔。用 `join` 固定位置和长度，保留大多数正常交点。避免穿过五官、文字或让一排旗杆在同处整齐断开。
- 人物约高 300 个绘图单位，髋高 171，肩髋间距 64，含盔头高 59。小头、高腰、长腿、极小脚尖。保持髋、膝、足的受力关系。满弓时握弓臂伸直，拉弦肘外张，短箭囊低挂腰后。
- 先画动作线和剪影，再加识别角色所需的装备。靠近镜头的线较重，后景细而疏。月夜留白画弯月、星点与帐篷。烟火用走向一致的开口曲线，马鬃和披风用长弧线。

## 制作流程

1. 读 [绘制与动作指南](references/drawing.md)，查看[满弓图](references/archer.png)、[射箭示例](examples/range.py)及[骑兵交点示例](examples/cavalry.py)。为每一镜列出起止帧、主动作、视线方向、镜头运动和声音落点。史实短片核对时间、地点和事件，清楚区分戏剧化动作。
2. 在项目工作区单独新建 `episodes/片名.py`，定义 `DURATION` 和 `draw(t)`。直接复用 `scripts/` 下的 `pen.py`、`ink.cpp`、`actors.py` 和 `rider.py`。按剧情画新道具和环境。保留原技能、示例及已交付版本。执行外部提供的 Python 剧集前先审阅代码。
3. 用独立、稳定命名的图层依次画远景、地面、角色、近景和屏幕文字。给动作安排预备、发力、接触和余势。跟拍、推近、冲击震动要对应叙事节点。用关节和曲线路径驱动动作。
4. 先渲染关键帧，放大检查毛边、单线、线头和断口，缩小检查长腿比例、身体重心、图形相切和字幕安全区。逐格检查遮挡处，确保露出的线头沿原笔方向，随交点移动。快动作逐格看接触前后，确认没有穿插、滑步、飞行物跳位或重复。
5. 输出用户需要的成片。用有权使用的声音或原创声音。检查音画时长与关键音效，抽看实际成片。交付下载链接并说明本次改动、未验证范围或已知问题。

## 运行

以下命令从技能根目录运行。安装后也可用脚本的绝对路径，并把剧集和输出指向当前项目。已在 Linux 和 Python 3.12 上验证。导入画笔时会用支持 C++17 的 g++ 在临时目录编译一次 `ink.cpp`，每个进程复用同一个 CPU 渲染器。系统还需 Cairo 和带 libx264 的 FFmpeg、ffprobe。中文标题需 Noto Serif CJK SC。Debian 或 Ubuntu 可安装 `g++ libcairo2 ffmpeg fonts-noto-cjk python3-venv`。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r scripts/requirements.txt
python scripts/check.py
python scripts/render.py examples/cavalry.py --still 1 --out output/horse.png
python scripts/render.py examples/range.py --still 1.35 --out output/bow.png
python scripts/render.py examples/range.py --out output/range.mp4
python scripts/render.py examples/range.py --master --out output/range-master.mp4
```

默认 1080 × 1080、24 fps。宽屏剧集在脚本顶层写 `WIDTH = 1920`，输出 1920 × 1080。输出路径需尚未占用。需要声音时传入 `--audio mix.wav`，短音轨补静音，长音轨按片长截断。省略时输出无声视频。输出 PNG 为一位图。兼容版使用 H.264 High 和可选 AAC，无损版使用 x264 QP 0 和可选 ALAC。渲染器会解码所有画格，比对原始 RGB 的 SHA256。失败时检查 FFmpeg 版本、范围映射及提示信息，保留已通过验证的母版。播放器缩放时可能显示平滑边缘。
