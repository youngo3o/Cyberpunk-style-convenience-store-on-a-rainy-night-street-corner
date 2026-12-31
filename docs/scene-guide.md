# 转角小馆 · 工程说明

[在线展页](https://youngo3o.github.io/night-mart/)　·　[Blender 工程](../night-mart.blend)　·　[街对面主图](../renders/street.png)　·　[高俯视](../renders/high.png)　·　[剖顶平面](../renders/cut.png)

工程默认打开第 26 帧，使用 18 号低机位观察入口和临街橱窗。视频均为 1280 × 900，24 帧/秒。

## 入口

[开关门短片](../night-mart-door.mp4)　·　[斜侧叠合](../renders/side.png)　·　[磨砂贴](../renders/detail.png)

中间两扇在内侧，边框窄，开向标记朝外。外侧两片玻璃用深色框固定，右侧保留磨砂贴。两层玻璃中心面相距 95 毫米。机箱下沿露出上轨，两侧下方设短导向件，通道中央保持平整。原门头的「欢迎光临」横板换为机箱和下视感应器。

| 15 号相机 | 时间线 | 观察位置 |
| --- | --- | --- |
| [合拢](../renders/closed.png) | 1–10 帧 | 中缝、活动扇和固定扇分界 |
| [打开途中](../renders/slide.png) | 第 26 帧 | 两扇等距移向左右，窄框与固定框错开 |
| [全开](../renders/open.png) | 38–58 帧 | 单扇行程 649 毫米，净开口约 1.30 米 |
| 闭合 | 第 88 帧 | 磨砂贴与固定框始终不动 |

[360° 环绕](../night-mart-360.mp4)使用 01 号相机，共 240 帧。门在第 184 帧后再次开启，到第 241 帧回到起始状态。机箱和感应器是模型，开门由关键帧控制，无实时行人检测。

## 商品

- [22 号包点近景](../renders/buns.png)中，三层共 36 只包点，采用五种轮廓，褶数从 5 到 12 不等。调整了顶部收口、褶线扭转、鼓起程度和高宽比。[16 号南窗](../renders/food.png)保留整座柜台的观察距离。
- [21 号冷柜近景](../renders/drinks.png)可检查纸盒、乳瓶、茶瓶和罐装饮料。上三层按同类分组，前排留出 10 个位置，有的露出后排，有的整列缺货。下三层保留原陈列。[17 号东窗](../renders/aisle.png)显示整排冷柜。

## 遮雨与积水

[落雨短片](../night-mart-puddle.mp4)　·　[排水篦](../renders/curb.png)　·　[檐下砖面](../renders/apron.png)　·　[后巷与屋面](../renders/roof.png)

工程内嵌 1536 × 1280 的「街角 · 标高与遮雨场」。红通道表示路面积水，绿通道表示人行道受雨程度，蓝通道表示屋面湿度。檐口下保留干带，雨棚接缝下有局部湿痕。路缘低处和排水篦旁水带加宽。屋面依据设备遮挡和边缘位置调整湿度。

| 表面 | 着色器粗糙度 | 反光 |
| --- | --- | --- |
| 积水 | 0.102 | 单独的平缓法线，倒影轮廓清楚 |
| 湿沥青 | 0.249–0.496 | 颗粒打散高光 |
| 入口砖 | 干 0.563，湿 0.236 | 从檐下向街侧逐渐收窄 |
| 屋面 | 干 0.610，湿 0.348 | 保留宽而柔的光斑 |

雨滴和水圈按同一时间线配对。120 个落点中心都位于积水内，五个扩散阶段的波面采样各有超过 99.9% 位于水区。干湿分布根据现有几何位置预计算。移动檐口、路缘或设备后，需同步更新生成脚本中的位置并重新计算分布。

## 复现与检查

在项目根目录打开 PowerShell。使用 Blender 4.5 LTS，已用 4.5.17 验证。下方脚本通过 Blender 自带的 Python 执行。先将 Blender 加入 `PATH`，或将 `$blender` 设置为本机的 Blender 可执行文件绝对路径。

```powershell
$blender = (Get-Command blender -CommandType Application -ErrorAction Stop).Source
```

### 检查已保存的工程

这组检查覆盖自动门、街面机位、环绕动画、雨水和店内陈列。也可以直接在 Blender 中打开 `night-mart.blend` 编辑和预览，湿度贴图已内嵌。

```powershell
& $blender -b .\night-mart.blend --python-exit-code 1 -P source/check_operation.py -P source/check_street.py -P source/check.py -P source/check_weather.py -P source/check_kitchen.py
```

### 重新渲染静帧和视频

渲染脚本按 Cycles 与 NVIDIA OptiX 配置运行。需要支持 OptiX 的显卡和相应驱动。静帧写入 `renders/`。视频先将帧写入 `work/`，再由 Blender 编码为根目录的三个 MP4。重新渲染和编码会覆盖同名输出。

```powershell
& $blender -b .\night-mart.blend --python-exit-code 1 -P source/render.py -- street closed slide open side buns drinks food aisle curb apron high roof cut detail
foreach ($task in @('motion','puddle','video')) {
    & $blender -b .\night-mart.blend --python-exit-code 1 -P source/render.py -- $task
    if ($LASTEXITCODE) { throw "渲染失败 $task" }
    & $blender -b --factory-startup --python-exit-code 1 -P source/encode.py -- $task
    if ($LASTEXITCODE) { throw "编码失败 $task" }
}
```
