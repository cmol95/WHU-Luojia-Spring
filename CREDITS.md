# 出处、署名与使用范围

## 创作与制作

**使用的 AI 模型**　GPT 6.3 Astra　｜　**制作工具**　Codex、Blender

项目发起人提出[创作构想](PROMPTS.md)，提供校园生活细节和审片意见。制作工作包括编写场景生成程序、搭建校园和人物、设计镜头与动画、合成画面与声音。音乐、地图、字体及其他第三方素材的作者和来源另列于下文。

## 非商用声明

《又到珞珈春》是独立制作的非商业校园短片，仅作展示与学习交流。项目未授权将原创代码、模型、动画或渲染画面用于商业用途。如需将这些原创内容用于商业推广、付费产品或有偿项目，请先取得相应权利人的明确授权。

本声明不改变第三方素材和数据的原有许可。地图、字体、动作、录音等按下列来源及条款使用。仓库公开可读，项目未统一授予改编或再分发许可。

本片与武汉大学无官方隶属关系。校名、校园建筑和校巴标识用于交代取景地点。校徽和歌曲由使用者在本机提供，相关权利归各自的权利人所有。

## 校园与视觉标识

- 建筑、地形、花木与生活场景的资料按镜号列在[校园笔记](docs/校园.md)。摄影和视频资料用于观察形态与机位，保留出处链接。README 和笔记中的剧照由本项目的 Blender 镜头渲染。
- 凌波门的 S04、S43、S52 共用一处本地贴图路径。分包只附素色占位 PNG、安装面和映射。校名的立体字轮廓及牌匾仍在场景中。标识使用请参阅[武汉大学标识资料](https://www.whu.edu.cn/xxgk/wdbs.htm)。自备图片不会由脚本上传。
- [《水木之间》](https://github.com/FangWHao/Shuimu-Tsinghua)给本片的地点提示和工程分发提供了参考。武大的时间线、题字、分包和还原脚本在本项目中独立制作。

## 地图与地形

© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)。分包中由 OSM 派生的矢量、地名和相关数据库以 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 提供。运行 `python fetch.py --build` 可还原相关文件。模型经过投影、裁剪、简化、别名整理与地形修整。请保留[数据说明与完整署名](reference/geography/NOTICE.txt)。

produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

[Copernicus DEM 来源](https://dataspace.copernicus.eu/explore-data/data-collections/copernicus-contributing-missions/collections-description/COP-DEM) · [GLO-30 对应栅格](https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N30_00_E114_00_DEM/Copernicus_DSM_COG_10_N30_00_E114_00_DEM.tif)

## 人物、灯光与表面

- 人体、骨骼、眼睛和部分衣物采用 [MakeHuman 的基础资源](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data)和 [MakeHuman System Assets](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) 中的 CC0 资产。附带[许可说明](assets/figure/LICENSE.md)与[资产条款](assets/figure/LICENSE.ASSETS.md)。MakeHuman 应用程序的许可和资产许可分开，工程没有捆绑该应用程序。
- 行走、跑步与登阶的基础曲线从 9 段 120 Hz 动作记录中提取。编号为 07_01、08_03、35_03、37_01、35_17、35_20、83_34、83_28 和 113_19。仅使用派生的动作曲线和镜内关键帧。动作来自 [CMU Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu/)。该数据库的建设得到 NSF EIA-0196217 资助。
- 环境光和部分表面材质来自 [Poly Haven](https://polyhaven.com/license)，按 CC0 使用。具体作品、作者和原始扫描尺寸见[逐项索引](reference/PolyHaven.md)。

## 人物版新增素材

人物版的 18 种造型使用两类面部基底。上文非商业声明只涉及本项目有权决定使用范围的原创部分。下列素材的原有许可保持不变，请随使用场景保留作者、原作、许可和修改说明。

- 女性角色的面部、部分五官和发片源于 [Jungle Jim](https://sketchfab.com/jungle_jim) 的 [Alina Ip, realistic Asian woman (Animated)](https://sketchfab.com/3d-models/alina-ip-realistic-asian-woman-animated-600d4d4aa71c4181b2567a3605ce8c57)，原作标注 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。保留了头部组件，移除原身体和动画，重做面形、头颈连接、发型、表情和部分材质。署名文本随人物库保存。
- 男性角色使用 MakeHuman 网格。皮肤细节来自 Lee Perry-Smith 的 *Infinite, 3D Head Scan*，经 [three.js 素材目录](https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf/LeePerrySmith)获取。[原始许可文件](https://github.com/mrdoob/three.js/blob/dev/examples/models/gltf/LeePerrySmith/LeePerrySmith_License.txt)标注 [CC BY 3.0 Unported](https://creativecommons.org/licenses/by/3.0/)。工程重投影、混合了颜色、反光与位移纹理，分包未收录原扫描网格。
- 角色是影片中的虚构成年人。原作者没有为本片或其后续使用背书。自制副本、渲染结果或衍生素材对外使用前，请核对相应许可与第三方权利。

[可随作品保留的完整署名](docs/人物署名.txt) · [逐镜使用情况](docs/人物出镜表.csv) · [装配与修改](docs/人物.md)

## 字体

本片使用 6 个字体文件。随代码保留五个家族各自的版权声明和 SIL Open Font License。字体随素材分包还原。

| 字体 | 许可 |
|---|---|
| 柳建毛草 Liu Jian Mao Cao | [OFL](assets/fonts/LiuJianMaoCao/OFL.txt) |
| 龙藏 Long Cang | [OFL](assets/fonts/LongCang/OFL.txt) |
| 马善政 Ma Shan Zheng | [OFL](assets/fonts/MaShanZheng/OFL.txt) |
| 智芒行 Zhi Mang Xing | [OFL](assets/fonts/ZhiMangXing/OFL.txt) |
| 思源宋体 Source Han Serif CN，Medium 与 SemiBold | [OFL](assets/fonts/SourceHanSerifCN/LICENSE.txt) |

## 声音

- [Freesound 逐条来源](reference/field.json)列出 14 条 CC0 录音的作者、页面、许可与工程内文件名。录音经过取段、声像、响度和空间处理，与程序化声音混合。
- 音乐剪辑参照武汉大学原创音乐协会《合照》，朱旻作词，黄友敬作曲，群星演唱，收录于《珞樱 2013校庆珍藏版》。[武大新闻网](https://news.whu.edu.cn/info/1002/46568.htm) · [本机配乐方法](docs/声音.md)。歌曲、伴奏、人声分离结果、分离模型权重和带音乐的视频均不随附。
- 配乐、肖像、标识和再次发行的许可需按实际发布场景核对。自备素材可能进入生成的场景、图像、剪辑和成片，分享前请检查输出目录。

[返回首页](README.md)
