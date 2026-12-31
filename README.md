# 转角小馆 · Night Mart

一座雨夜里的赛博朋克街角便利店。斜切入口的双扇玻璃门自动开启，暖光从热食柜和临街橱窗照到人行道上。雨滴在路缘积水里形成涟漪，倒映店招和橱窗。使用 **Blender 4.5.17 LTS** 建模、布光，并以 **Cycles** 渲染。

![雨夜街对面的转角小馆](renders/street.png)

## 场景

| 项目 | 参数 |
| --- | --- |
| 场景 | 街景、剖顶平面 |
| 主场景物体 | 250 个，含 169 个网格物体、49 盏灯、25 台相机和 7 个空物体 |
| 主场景材质 | 139 种 |
| 主图 | 2880 × 1620，Cycles |
| 环绕动画 | 1280 × 900，24 fps，共 240 帧 |

街景场景可切换入口、热食柜、冷柜和排水口等机位。剖顶场景用于查看店内布局。湿度贴图已内嵌在 `.blend` 文件中。

## 文件

| 文件 | 内容 | 大小 |
| --- | --- | ---: |
| [`night-mart.blend`](night-mart.blend) | 可编辑的 Blender 工程，默认打开第 26 帧 | 10.7 MB |
| [`renders/street.png`](renders/street.png) | 街景主渲染图 | 6.8 MB |
| [`night-mart-360.mp4`](night-mart-360.mp4) | 360° 环绕，10 秒 | 14.4 MB |
| [`night-mart-door.mp4`](night-mart-door.mp4) | 平移门开关，4 秒 | 3.2 MB |
| [`night-mart-puddle.mp4`](night-mart-puddle.mp4) | 路缘积水涟漪，3 秒 | 1.8 MB |

打开 [在线展页](https://youngo3o.github.io/night-mart/) 可切换机位和播放短片。下载项目后，也可在本地浏览器中打开 `index.html`。

## 重渲染

在项目根目录运行下列命令。第一条使用工程保存的画质设置，第二条以十分之一分辨率渲染预览。

```powershell
blender -b night-mart.blend -o //work/street- -F PNG -f 26
blender -b night-mart.blend --python-expr "import bpy; s=bpy.context.scene; s.render.resolution_percentage=10; s.cycles.samples=8" -o //work/preview- -F PNG -f 26
```

其他机位、视频编码和场景检查的命令见 [工程说明](docs/scene-guide.md)。
