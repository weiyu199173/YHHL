# 业火红莲 · 三维数字角色初版 v0.1
> 2026-12-31 | 原创可编辑预览资产，非写实最终验收版 | 独立资产分支

本次将项目原始人物三视图与上身细节作为视觉参考，建立可直接继续精雕、绑定、动画和运行测试的三维角色底稿。角色是虚拟数字伙伴，所有机械外观部件仅用于视觉表达。

## 资产

| 文件 | 说明 |
|---|---|
| [角色模型/redlotus-avatar.vrm](../../角色模型/redlotus-avatar.vrm) | VRM 1.0 人形角色，供已有 Three.js / three-vrm 角色系统选择 |
| [redlotus-avatar.glb](redlotus-avatar.glb) | 通用 glTF 2.0 二进制模型，含骨骼、材质、表情、5 个动画，可独立使用 |
| [redlotus-avatar.blend](redlotus-avatar.blend) | Blender 4.3.2 可编辑文件，模型、权重、形态键、动作、预览场景全部包含 |
| [build_avatar.py](build_avatar.py) | 完整原创几何、着色器、角色绑定和导出生成脚本，不依赖第三方模型、贴图或原始参考图文件 |
| [asset-stats.json](asset-stats.json) | 真正模型规模、动作和表情统计 |
| [loader-test-result.json](loader-test-result.json) | 项目兼容版本 GLB / VRM 加载、骨骼变换、表达式及采样顶点形变检查 |
| [vrma-test-result.json](vrma-test-result.json) | 现有项目“待机站立”VRMA 通过实际动作重定向测试 |
| [SHA256SUMS](SHA256SUMS) | 对已交付的源文件、二进制、渲染图及验证文件进行校验 |

全部预览由同一个三维 Blender 模型直接渲染，**不是**概念图生成器另画的图片。

![三分之四视角](preview-full.jpg)

| 正面 | 侧面 | 后面 |
|---|---|---|
| ![正](preview-front.jpg) | ![侧](preview-side.jpg) | ![背](preview-back.jpg) |

[上身特写](preview-portrait.jpg) · [真实骨骼招手姿势](preview-greeting.jpg)

## 视觉设计对照记录

- **已建立**：红色主衣/金属壳，黑色高领、拉链、装饰带和腰部暗色部件；银色耳罩、前臂和胫部护片；分层肩关节、肘膝腕踝装饰；黑红手套。
- **已建立**：深红棕色侧扫刘海和长高马尾、冷青前额识别点与脸侧标志、红色多层不规则环状线缆、耳机和双圆形颈部装饰、背部脊柱式装饰条。
- **待精雕**：原图中的写真级面部相似度、发丝更细的体积和遮挡、真实皮肤/布料微细纹理、肩胸/腰腿外壳转折、硬表面倒角、装饰件小细节、手指姿势和连贯自然表情。当前为初版风格化几何，不宣称高写实或完全还原。
- 原始私人参考图只用于视觉对照，没有复制进源文件、生成脚本或上传到仓库；不包含第三方模型或贴图。

## 数字资产规模

- 28,691 个源顶点 / 55,818 个三角形，1 个源蒙皮网格、13 种 PBR 材质（glTF 13 个蒙皮图元）；无外部贴图。源骨架 57 根骨骼，其中 54 根已映射为 VRM 1.0 HumanBones，包含手指、眼、脊柱等。
- Blender 米制，休止姿势为 T-pose，Blender 面向 -Y，导出 glTF 面向 +Z。模型和环线总高约 1.8 米。
- 5 个基本 FK 动作：`Idle_Breathe`、`Greeting_Wave`、`Listening`、`Acknowledge_Nod`、`Walk_Cycle`（简单原地步行，不是已有完整动作系统的替换）。
- 基础 8 个形态键：微笑、左右眨眼、`aa / ih / ou / ee / oh` 口型；VRM 另组合双眼 blink。只是形态目标，后续语音系统可以控制，不含音频或 ASR/TTS 实现。
- PBR 渲染不依赖纹理加载；桌面运行建议低负载环境光、按可见性暂停渲染，并实测关键帧率/CPU/GPU/RSS。55.8k 三角形是当前可编辑候选，不保证 Intel HD 6000 或任意电脑上的流畅帧率。
- 发辫、线缆和壳体为初稿蒙皮/几何效果，没有 SpringBone 或碰撞模拟，极端动作可能穿插；后续从此源文件精雕、瘦身、优化皮肤拓扑与变形，制作可靠 LOD。

## 实测

| 项目 | 结果 |
|---|---|
| Blender 4.3.2 CPU 实际构建、6 张预览渲染 | 通过 |
| 直接重新打开 .blend，核对 57 骨、8 形态键、5 动作 | 通过 |
| Three.js 0.164.1 GLTFLoader 加载 GLB，5 动作可解析 | 通过；真实 Mixer 动画后 558 个抽样顶点中 377 个发生大于 1 mm 位移 |
| 项目使用的 @pixiv/three-vrm 2.1.3 实际加载 VRM，Humanoid 骨骼与 9 个表情预设绑定 | 通过 |
| @pixiv/three-vrm-animation 3.5.1 加载项目原有 `动作资产/待机站立.vrma`，53 个动画轨道，重定向到新 VRM 骨架 | 通过，实际原始骨骼变换变化 |
| 现有 Electron 软件 UI 端到端、本机 Ubuntu/旧硬件性能、所有动作自然度、视觉真人验收 | 尚未验证 |

VRM 以 HumanBones 为主。若使用 VRM 路径，推荐用现有 VRMA 通过规范化人形骨骼重定向；嵌入的 5 个直接骨骼动画已在 GLB 路径验证，未承诺与 VRM 自动归一化骨骼同时播放无冲突。

现有项目代码 `get-models` 有读取 `角色模型/` 下 .vrm 的路径，所以模型直接放在该目录；现有 `get-vrm-path` 默认仍有历史 macOS 硬编码问题，本分支不改运行逻辑或替换默认角色，也不改任何现有动作文件。接下来可在独立桌面原型中接入新资产。

## 可重复构建/测试

在安装 Blender 4.3.2 的电脑执行（不需 Blender 插件或第三方几何）。

```bash
# 在仓库根目录
OUT="$(mktemp -d)"
blender -b -t 6 -P assets/redlotus-avatar-v0.1/build_avatar.py -- "$OUT"
# 下载同项目兼容版 Three.js 依赖，放独立测试目录，不污染应用依赖
REPO="$(pwd)"
TEST="$(mktemp -d)"
cp assets/redlotus-avatar-v0.1/{package.json,verify.mjs,verify-vrma.mjs} "$TEST/"
(cd "$TEST" && npm install --ignore-scripts && node verify.mjs "$OUT" && node verify-vrma.mjs "$OUT" "$REPO/动作资产/待机站立.vrma")
sha256sum -c assets/redlotus-avatar-v0.1/SHA256SUMS
```

已上传文件的完整性以校验和为准；重新生成不同 Blender 版本的文件可能产生不同二进制字节流。

此次仅上传独立候选资产。不等同于发布，不影响 main、叩问或本机应用。VRM 元数据为候选审查用途填入保守使用选项；正式资产授权方式由项目所有者决定。
