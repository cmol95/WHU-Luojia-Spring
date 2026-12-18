# 又到珞珈春 · WHU Luojia Spring

**使用的 AI 模型**　GPT 6.3 Astra　｜　**制作工具**　Codex、Blender

> **非商用声明**　本项目仅作非商业展示与学习交流，未授权将原创内容用于商业用途。第三方素材遵循各自的许可。详见[使用范围与署名](CREDITS.md)。

![清晨的狮子山，林梢间的老图书馆与片名](docs/stills/spring.jpg)

夜雨停了。东湖边，第一片花瓣落进水里。九点的樱花大道上，有人收了伞，有人把手机举过头顶。从老斋舍中间的拱门拾级而上，穿过一道蓝瓦横廊，就看见了老图书馆。

《又到珞珈春》是一部以武汉大学为背景的独立三维短片。这里收录了拍摄用的 Blender 场景、校园总图、程序化建模脚本、分镜、地标题字和本地声音工程。可以只打开一栋建筑所在的镜头，也可以从空场景重新制作全片。

**3 分钟 · 24 帧/秒 · 52 个拍摄镜头 · 2.39∶1 · 净画和地标两版**

[分镜表](docs/分镜表.md)　[校园与实景参照](docs/校园.md)　[制作与渲染](docs/制作.md)　[音乐和环境声](docs/声音.md)　[分包与校验](docs/分包.md)　[重建对照](docs/复现.md)　[创作提示](PROMPTS.md)　[素材与署名](CREDITS.md)

| 樱花大道 · S12 | 百步梯尽头 · S18 |
|:---:|:---:|
| ![樱花大道上的行人](docs/stills/avenue.jpg) | ![登上樱顶时的老图书馆](docs/stills/stair.jpg) |

## 先看一镜

先装 [Blender](https://www.blender.org/download/) 和 Python。工程在 Windows、Blender 5.2.6 LTS、CPython 3.11 下测试。选取资源的脚本也支持 CPython 3.14。下面用 PowerShell 演示，在仓库根目录运行。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe fetch.py --shot S18
```

打开 `shots/S18.blend`，按数字小键盘 0 进入相机，拖动时间轴的第 1 至 360 帧。从樱花大道走上樱顶的这 15 秒，从全片第 55 秒开始。

只看模型时，Python 3.11 至 3.13 仅需安装 `zstandard`，3.14 可以直接运行 `fetch.py`。资源来自 [Releases](https://github.com/cmol95/WHU-Luojia-Spring/releases) 的 `sources-v1`。有本地分包时，把 `sources-v1` 和仓库目录并排放置即可离线还原。下载前可加 `--plan` 查看用量。

| 想看什么 | 运行 `python fetch.py` 时加入 | 首次获取 | 打开 |
|---|---|---:|---|
| 花萼与雨珠 | `--shot S11` | 111 MiB | `shots/S11.blend` |
| 百步梯长镜头 | `--shot S18` | 305 MiB | `shots/S18.blend` |
| 校园山水和建筑位置 | `--master` | 1.33 GiB | `shots/珞珈山_校园总图.blend`，切换第 1 至 8 帧 |
| 全部拍摄镜头和合成素材 | `--film` | 2.22 GiB | `shots/` |
| 从程序重建所需的输入 | `--build` | 433 MiB | 按下文运行 `rebuild` |
| 全部资源 | 不加选项 | 2.48 GiB | 展开后约 15.88 GiB |

## 渲染和合成

下文的 `python` 指前面虚拟环境里的解释器。将 `BLENDER_EXE` 设为本机 Blender 路径，已加入 PATH 时可省略。先试渲第 11 镜的一帧，再输出这三秒的两版影片。

```powershell
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
.\.venv\Scripts\python.exe film.py render --shot S11 --sample --width 640 --samples 3
.\.venv\Scripts\python.exe film.py produce --shot S11 --width 640 --samples 3
```

试帧在 `build/samples/`，完整底片在 `build/frames/`，影片在 `build/exports/`。不指定镜号时，脚本依次加载 52 个镜头，合成时再加上三秒片尾题字。默认输出 1080p，`--width 3840` 输出 3840 × 2160，画面有效区域为 3840 × 1608。

```powershell
.\.venv\Scripts\python.exe film.py rebuild --shot S11
.\.venv\Scripts\python.exe film.py render --shot S11 --rebuilt --sample
.\.venv\Scripts\python.exe film.py produce
```

第三行将制作完整的 3 分钟影片，耗时取决于电脑配置。机器资源有限时可按镜号分次渲染。重建会另存为 `shots/S11.rebuilt.blend`，保留原有场景。详见[单镜、总图、续渲及可选的 Blender MCP](docs/制作.md)。

## 自备校徽和音乐

- **校徽**　凌波门的三个镜头保留圆形安装位，默认是一块素色面板。将有权使用的正方形 PNG 放在 `local/WHU-1893.png`，若已有素色占位图可用原图替换。重开场景或重新渲染后生效。校名字样独立保留。
- **音乐**　默认只有风、水、脚步等环境声。将自己的 MP3 放在 `local/music.mp3`。已有合成片段时运行 `python film.py compose --remux` 即可换配乐。原剪辑以武汉大学原创音乐协会的《合照》为参照。[声音说明](docs/声音.md)列出同版录音的剪点、人声处理和其他 MP3 的用法。

仓库与分包均不附带校徽原图、歌曲、人声分轨或带音乐的成片。`local/`、`build/` 和还原出的模型默认由 Git 忽略。

## 尺度和出处

本片采用米制场景，地形与建筑按公开地图、地表高程、历史资料和多角度照片推演。百步梯的级数、宿舍不可见的半间、树位和地面高差都有估算。总图适合查看山水和校园空间关系，测绘精度、室内覆盖范围及校巴车型判断见[校园笔记](docs/校园.md)。

项目独立制作，与武汉大学无官方隶属关系。地理要素来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，使用了经处理的 Copernicus DEM。第三方素材各有许可，使用或转发前请阅读[完整署名与使用范围](CREDITS.md)。

## 版权与免责声明

我曾在武汉大学读书。《又到珞珈春》是我为纪念母校、探索 AI 辅助建模而独立创作的非商业项目，与武汉大学不存在官方隶属、合作或授权关系。

校园场景结合公开资料与个人记忆进行艺术化还原，部分细节经过推演，仅供艺术欣赏和技术交流，请勿用于测绘、导航或工程设计。

校名、校徽、建筑形象、商标及其他第三方素材涉及的权利归各自权利人所有。未经授权，请勿将本项目的原创内容用于商业用途。第三方素材和数据遵循各自的许可，详见[出处、署名与使用范围](CREDITS.md)。

**如您认为本项目中的内容侵犯了您的合法权益，请通过 [GitHub Issues](https://github.com/cmol95/WHU-Luojia-Spring/issues/new) 联系我**，并注明相关文件或画面及权利主张。我会及时核实，视情况修改、替换或删除相关内容。请勿在公开留言中上传身份证件或其他敏感资料。
