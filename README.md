# 又到珞珈春 · WHU Luojia Spring

**[在哔哩哔哩观看《又到珞珈春》（第 2 P）](https://www.bilibili.com/video/BV12rU8ziEDw/?p=2)**

**使用的 AI 模型**　GPT 6.3 Astra　｜　**制作工具**　Codex、Blender

> **非商用声明**　本项目仅作非商业展示与学习交流，未授权将原创内容用于商业用途。第三方素材遵循各自许可。详见[出处、署名与使用范围](CREDITS.md)。

![清晨的狮子山，林梢间的老图书馆与片名](docs/stills/spring.jpg)

夜雨停了。东湖边，第一片花瓣落进水里。九点的樱花大道上，有人收了伞，有人把手机举过头顶。傍晚，图书馆的灯亮了，早上拍的那张照片就放在书桌上。

《又到珞珈春》是一部以武汉大学为背景的独立三维短片。可以打开一镜，沿着老斋舍的石阶走上樱顶，也可以在本机重建校园、调整表演、渲染和剪辑整部影片。

**3 分钟 · 52 个摄影镜头 · 24 fps · 2.39∶1 · 1080p / 4K · 净画与地标两版**

[新版 Release](https://github.com/cmol95/WHU-Luojia-Spring/releases/tag/sources-v2)　[版本记录](docs/版本记录.md)　[人物与镜头](docs/人物.md)　[分镜表](docs/分镜表.md)　[校园考据](docs/校园.md)　[制作](docs/制作.md)　[声音](docs/声音.md)　[素材下载](docs/分包.md)　[复现记录](docs/复现.md)　[创作提示](PROMPTS.md)

## 人物版 · sources-v2

| 00:46　收起透明雨伞 | 00:55　走上百步梯 |
|:---:|:---:|
| ![收伞的短发同学和透过伞面的台阶](docs/stills/umbrella.jpg) | ![同伴穿过老斋舍的拱门沿着台阶往上走](docs/stills/steps.jpg) |
| 01:22.5　抱书穿过拱券 | 02:31　图书馆窗前 |
| ![抱书经过石墙的同学](docs/stills/books.jpg) | ![窗边小憩，桌上摆着早晨的照片](docs/stills/reader.jpg) |

这次为 29 个镜头重新装配了 18 位角色，改动了 99 个动作位。一个角色可能在几个镜头里出现，远处人群仍有沿用的原模型。新版保留原机位、剪辑点和总时长。人物造型使用 Jungle Jim 与 Lee Perry-Smith 的素材，详见[原作与改动](CREDITS.md#人物版新增素材)。

想把人物场景另存后再渲染？可以先看[29 个镜头的试帧对照](docs/复现.md#人物版的两种渲染方式)，再用收伞镜头试一次。

**已经有第一版素材**　更新本仓库的代码，保留原有的 `shots/`、`assets/` 和 `.sources/`。如果第一版素材已全部还原，用 `python fetch.py --upgrade` 只补 5 个新包，约 258.7 MiB。两版素材配合使用，原镜头保留。只下载过几镜的读者直接运行下方的单镜命令即可。

**第一次使用**　下载[人物版代码](https://github.com/cmol95/WHU-Luojia-Spring/archive/refs/tags/sources-v2.zip)并解压，或克隆这个仓库。代码包不含大型模型。下方命令会按镜号从两个 Release 中选取所需资源，无需逐个下载附件。

## 先打开一个人物镜头

本项目在 Windows、[Blender 5.2.6 LTS](https://www.blender.org/download/) 和 CPython 3.11 下制作。请在仓库根目录的 PowerShell 中运行。将 `BLENDER_EXE` 改为本机路径，Blender 已加入 PATH 时可跳过这一行。

```powershell
py -3.11 -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
$env:BLENDER_EXE = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
& $py film.py cast --shot S15
```

打开 `shots/S15.cast.blend`，按数字小键盘 0 进入相机。第 18 帧可以看到短发和两手握伞的姿势。把镜号换成 `S18`，即可查看从樱花大道走到樱顶的 360 帧长镜头。直接打开 `shots/S15.blend` 仍然能看到第一版。

## 试一帧或渲整片

以下命令沿用上面的 `$py`。每行都可独立运行。默认渲染时在内存中装配人物，无需预先运行 `cast`。如果已经在人物副本里做了修改，请在渲染、合成和剪辑命令上都加 `--prepared`。

```powershell
# 低采样检查收伞镜头的中间帧
& $py film.py render --shot S15 --sample --width 640 --samples 4

# 用三秒花朵特写测试渲染、声音和两种画面
& $py film.py produce --shot S11 --width 640 --samples 3

# 完整 1080p 或原生 4K，按需选一行
& $py film.py produce
& $py film.py produce --width 3840
```

试帧写入 `build/samples/`，底片写入 `build/frames/`，成片写入 `build/exports/`。4K 有效画面为 3840 × 1608，输出 3840 × 2160。全片可分批渲染，单独合成。`--classic` 可沿用第一版人物与底片目录。详见[制作步骤、续渲与 Blender MCP](docs/制作.md)。

## 按需下载

| 想查看的内容 | 在 `python fetch.py` 后加 | 从零下载约 |
|---|---|---:|
| 花萼和雨珠 | `--shot S11` | 111 MiB |
| 收伞人物及对应机位 | `--shot S15` | 328 MiB |
| 百步梯长镜头 | `--shot S18` | 411 MiB |
| 仅人物版的新增文件 | `--upgrade` | 259 MiB |
| 校园总图与 14 个关联场景 | `--master` | 1.33 GiB |
| 重建所需的输入 | `--build` | 691 MiB |
| 全部摄影镜头和合成素材 | `--film` | 2.55 GiB |
| 全部素材 | 不加选项 | 2.74 GiB |

`fetch.py` 负责还原基础文件，`film.py cast` 负责生成可直接打开的人物副本。只取资源时，Python 3.11 至 3.13 需要 `zstandard`，3.14 可使用内置解压模块。可先加 `--plan` 查看用量。离线目录和 SHA-256 检查见[分包说明](docs/分包.md)。

## 自备校徽和音乐

- **校徽**　凌波门 S04、S43、S52 保留校名字样和圆形安装位。把有权使用的正方形 PNG 放在 `local/WHU-1893.png`，如有素色占位图可将其替换，重新打开场景并重渲有关镜头。
- **音乐**　默认播放风、水和脚步等环境声。可将自己的 MP3 放在 `local/music.mp3`。已有两版调色片段时，按原参数运行 `python film.py compose --remux` 即可换音乐。原剪辑以武汉大学原创音乐协会的《合照》为参照。[声音说明](docs/声音.md)列出剪点与可选的人声处理。

仓库与分包均不附带校徽原图、歌曲、人声分轨、私人审片工程或成片。生成场景与本机媒体由 Git 忽略。自行分享导出物前，请检查其中的个人素材和第三方署名。

## 尺度、版权与反馈

我曾在武汉大学读书。《又到珞珈春》是我为纪念母校、探索 AI 辅助建模而独立创作的非商业项目，与武汉大学不存在官方隶属、合作或授权关系。

校园采用米制场景，根据公开地图、高程、历史资料、实景影像和个人记忆进行艺术化还原。石阶级数、宿舍不可见区域、树位与高差有估算。详见[校园笔记](docs/校园.md)。请勿用于测绘、导航或工程设计。

地理要素来自 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，使用了经处理的 Copernicus DEM。校名、校徽、建筑形象、商标及其他第三方素材涉及的权利归各自权利人所有。未经授权，请勿将本项目的原创内容用于商业用途。第三方素材和数据遵循各自的许可，详见[完整署名与使用范围](CREDITS.md)。

**如您认为本项目中的内容侵犯了您的合法权益，请通过 [GitHub Issues](https://github.com/cmol95/WHU-Luojia-Spring/issues/new) 联系我**，并注明相关文件或画面及权利主张。我会及时核实，视情况修改、替换或删除相关内容。请勿在公开留言中上传身份证件或其他敏感资料。
