<div align="center">

<img src="docs/assets/hero-banner.png" alt="Yuuhann Video Studio · 内容驱动的双轨 AI 视频导演引擎" width="100%">

<h1>Yuuhann Video Studio</h1>

<p><b>从选题、口播稿或原始录屏做成片。用 Edge-TTS 配音、实录演示和按需生图，按每期内容设计镜头与动效，成片验收后可配套交付双比例封面与发布文案。</b><br>
<i>Content-first video production for Codex, Claude Code &amp; Antigravity. Create or recut videos with Edge-TTS, browser captures, original artwork and custom Remotion motion, then prepare two cover formats and publishing copy.</i></p>

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-059669.svg" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Agent_Skill-SKILL.md-2563EB" alt="Agent Skill">
  <img src="https://img.shields.io/badge/Edge--TTS-Yunxi_%26_300%2B-0EA5E9" alt="Edge-TTS Built-in">
  <img src="https://img.shields.io/badge/Remotion-4.0_Toolkit-4F46E5" alt="Remotion 4 Toolkit">
  <img src="https://img.shields.io/badge/Codex_%7C_Claude_%7C_Antigravity-Ready-111827" alt="Multi-Agent Ready">
</p>

<p>
  <a href="#-为什么做这个-skill">设计初衷</a> ·
  <a href="#-以内容为准定审美不套模板">核心理念</a> ·
  <a href="#-双轨生产与内置工具链">双轨与配音</a> ·
  <a href="#-成片动效实录预览">成片预览</a> ·
  <a href="#-按需生图与示范角色资产">IP 按需生图</a> ·
  <a href="#-双比例封面与发布文案">封面与发布文案</a> ·
  <a href="#-开箱即用的工程套件">工程套件</a> ·
  <a href="#-快速安装">快速安装</a>
</p>

</div>

---

## 💡 为什么做这个 Skill

让 AI 帮忙剪视频或制作产品讲解片，最容易卡在两个极端：

1. **所有视频长成一个样（套模板症）**：硬搬固定的章节卡、固定排版和固定动效，做出来像同一套 PPT 换壳朗读——既脱离这一期想讲的内容本身，也没有真机交互与视觉起伏。
2. **工具链路零散，出片门槛高**：写完稿还得自己找配音工具对齐时间轴、缺契合剧情的 IP 配图、录屏慢放光标掉帧、原始录屏小窗缩放露出白边黑角，渲染完才发现黑帧或响度失衡。

`yuuhann-video-studio` 吸收了 **xilo（[`@xilo2991`](https://x.com/xilo2991/status/2091071218963411453)）知识类视频 A/B-roll 导演方法论** 与实战工程踩坑经验——**既帮你把频道视觉基调、语音配音（自带免费 Edge-TTS）、真机实录、按需生图和质检流水线打通；又把每期视频的版式、动效、B-roll 与音效编排彻底还给“内容本身”。**

---

## 🎯 以内容为准：定审美、不套模板

这正是本 Skill 最核心的设计分界线——**把该统一的审美与底层工程标准化，把该变化的表达自由完整留给每一期视频**：

| 跨视频沉淀下来的频道锚点（Keep Cohesive） | 必须随每期内容重新设计（Never Cookie-Cutter） |
| :--- | :--- |
| **色彩与质感基调**：暖雪花石膏摄影棚 + 黑曜石玻璃等可定制品牌配色 | **版式与分栏结构**：全屏演示、左右对比、SVG 架构图或大字冲击按需重排 |
| **角色造型与视觉识别度**：三视图/定妆锚点锁定线条、服饰与细节特征 | **动效与转场设计**：随话题情绪与交互隐喻自由编排，拒绝机械复制相同动画 |
| **真机实录与质检防线**：`1.0x 30fps` 录制、音频归一化、零黑帧与响度达标 | **A/B-roll 节奏与角色配比**：该讲故事就给角色舞台，该演示证据就让出全屏 |
| **便携脚本工具箱**：Edge-TTS、EDL 精剪、小窗稳裁、白底抠图与渲染验收 | **BGM 曲风、配音语速与音效密度**：服务当下内容氛围，不强塞固定音色/口号 |

---

## 🔀 双轨生产与内置工具链

<div align="center">
  <img src="docs/assets/workflow-strip.png" alt="以内容为导向的双轨 AI 视频制作与质检流程" width="96%">
  <br><sub>左：构思文案与免费配音/时间轴 ｜ 中：内容驱动 A-roll 角色舞台 + 真机 B-roll 自由组合 ｜ 右：关键帧点检与自动化音画质检</sub>
</div>

<br>

### 两条通用生产赛道
| 模式 | 适用输入 | Agent 如何推进 |
| :--- | :--- | :--- |
| **Lane A · 从零创作** | 主题、灵感、草稿、口播逐字稿 | 润色去 AI 味文案 → 调用内置 **Edge-TTS**（或自选 TTS/真人录音）一次性生成配音与毫秒时间轴 → 按内容编排 A/B-roll 分镜 → 实录真实网页/代码 B-roll + 按需调生图补充 IP 新动作 → 自由设计 Remotion 工程并质检导出 |
| **Lane B · 带人物小窗长录屏重剪** | 原始长录屏 / 真人口播长视频（如 Screen Studio `.mp4`） | `faster-whisper` 词级 ASR + **10ms RMS 波形自动去气口与压停顿**（`1.25x` 保音高，人声/全屏录屏/人物小窗三轨锁帧同步）→ `stabilize-pip.py`（支持**圆形 / 圆角方形**小窗）防跳动稳裁 → 按「留原屏 / 切极简动效 B-roll」决策矩阵切镜 + 四区不打架高频穿插小猫 IP → 全段试听与质检（详见 [`screen-recording-recut-guide.md`](./references/screen-recording-recut-guide.md)） |

### 内置免 Key 微软 Edge-TTS 配音（包含「云希」等 300+ 语音）

无需任何付费 API Key，Skill 直接内置 [`scripts/generate-tts.py`](./scripts/generate-tts.py)（基于 Python `edge-tts` + `ffmpeg`），一条命令即可导出归一化旁白音频、`.srt` 字幕与严格咬合每句真实时长的 Remotion `timing.json`（完整音色与语速建议见 [`references/voiceover-edge-tts.md`](./references/voiceover-edge-tts.md)）：

```bash
python3 scripts/generate-tts.py \
  --text-file script.txt --by-line \
  --voice zh-CN-YunxiNeural --rate +20% --gap 0.14 --normalize \
  --srt narration.srt --timing-json timing.json -o narration.mp3
```

> 可以选用 Edge-TTS 的云希等音色，也可以接入真人录音或经授权的频道专属配音。后续剪辑使用选定音轨的实际时长与时间轴。

---

## 🎬 成片动效实录预览

以下动态预览全部截取自本 Skill 生成的纯 A/B-roll 科普与产品展示成片（包含插画舞台、实时动效对比卡片、真实 30fps 浏览器交互实录与暗色对比展示，**无任何固定版式死套**）：

<div align="center">
  <img src="docs/assets/demo-reel.gif" alt="纯 A-roll 与真机 B-roll 动效成片预览" width="88%">
  <br><sub>多节点角色协作舞台 · 实时矢量对比分析 + 角落反应贴纸 · 真机满帧 30fps 浏览器操作实录 · 暗黑玻璃交互汇总</sub>
</div>

---

## 🎨 按需生图与示范角色资产

<div align="center">
  <img src="docs/assets/ip-showcase.jpg" alt="内置示范角色三视图、6 枚透明底反应贴纸与横版场景参考" width="96%">
  <br><sub>随包附带的 16 张开箱示范角色包（三视图母版 / 透明贴纸 / 多视角场景）——可直接选用，更鼓励按每期剧情按需扩展新画面</sub>
</div>

<br>

- **存量图不够表达时，主动调生图（如 Codex Image Generation）丰富画面**：只要新视频出现了特定道具、剧情反转、场景隐喻或新情绪表达，不必硬凑旧图——Skill 会指导 Agent 基于 **三锚点法则**（三视图 + 定妆照 + 近似场景）现场生成动作贴合、画风一致且画面内零文字的新插画；新生成白底贴纸可一键用 `cutout-stickers.py` 精抠保留白色高光。
- **开箱试用 & 自由替换**：仓库内置 16 张高一致性的示范小猫角色与像素助手素材，可以直接用来起手拍第一条片；也完全支持按 [`ip-character-guide.md`](./references/ip-character-guide.md) 替换为你的个人 IP、真人出镜或纯无角色 B-roll。
- **工程化防穿帮守则**：针对具备单侧饰品的示范角色禁用 `flipX`，按目标发布平台按需调整安全区留白，避免角标与主画面相互遮挡。

---

## 🖼 双比例封面与发布文案

从零制作或长素材重剪通过验收后，默认在项目的 `封面方案/` 交付两张 PNG，以及备选标题、发布简介和话题标签。抖音向标题默认控制在 30 字以内。

| 封面 | 文件 | 建议尺寸 |
| :--- | :--- | :--- |
| 3:4 竖版 | `cover_3x4.png` | 1200 × 1600 |
| 4:3 横版 | `cover_4x3.png` | 1600 × 1200 |

在 Codex 中使用内置 Image Generation。两个画幅分别用本期的标题、界面或结果图排版，可以延续频道配色和角色，也可以按内容更换构图或生成新动作。交付前检查出图比例、文字和留白。示例和操作方法见[封面设计指南](./references/cover-design-guide.md)。

---

## 🧰 开箱即用的工程套件

文档采用渐进式组织（Progressive Disclosure），Agent 仅按任务阶段加载所需参考规范与脚本：

<details>
<summary><b>展开查看全部内置参考文档、脚本与 Remotion 起手积木清单</b></summary>

### 1. 参考文档 (`references/`)
- [`xilo-ab-roll-director.md`](./references/xilo-ab-roll-director.md) —— 内容优先的 A/B-roll 导演方法、反模板四步法与多视角表达
- [`screen-recording-recut-guide.md`](./references/screen-recording-recut-guide.md) —— 带人物小窗长录屏重剪全流程（10ms 波形去气口、圆形/方形小窗提取稳裁、留原屏 vs 切动效 B-roll 决策矩阵、四区不打架 IP 穿插法）
- [`voiceover-edge-tts.md`](./references/voiceover-edge-tts.md) —— 微软 Edge-TTS 免 Key 配音配置、常用中英文音色与语速参考
- [`ip-character-guide.md`](./references/ip-character-guide.md) —— 原创角色一致性法则、Codex 按需三锚点生图与 16 张示范资产清单
- [`remotion-design-system.md`](./references/remotion-design-system.md) —— 审美基调与自由排版边界、平台自适应安全区、Remotion 底层避坑
- [`audio-qa-checklist.md`](./references/audio-qa-checklist.md) —— 双通道声音链路、按内容适配 BGM/SFX、可选片尾与双阶段交付质检
- [`cover-design-guide.md`](./references/cover-design-guide.md) —— 双比例封面、视觉参考与发布文案

### 2. 自动化实用脚本 (`scripts/`)
| 脚本 | 核心能力 |
| :--- | :--- |
| [`generate-tts.py`](./scripts/generate-tts.py) | 免费微软 Edge-TTS 配音合成，自动对齐真实音频时长输出 `timing.json`、`.srt` 与响度归一化音频 |
| [`edl-cutter-template.py`](./scripts/edl-cutter-template.py) | 10ms RMS 波形自动去气口与压停顿 + 人声/全屏录屏/人物小窗三轨锁帧同步精剪 + `qsin` 微渐变与 `-16 LUFS` 归一 |
| [`stabilize-pip.py`](./scripts/stabilize-pip.py) | 自动逐帧识别 Screen Studio 大小切换录屏小窗并稳裁（支持 `--shape circle` 圆形与 `--shape squircle` 圆角方形），消除白边与黑角 |
| [`cutout-stickers.py`](./scripts/cutout-stickers.py) | 外缘洪水填充与抗锯齿溢色去除的白底贴纸精抠脚本，保留白色高光与毛发细节 |
| [`verify-render.sh`](./scripts/verify-render.sh) | 导出后一键校验音视频流规格、黑帧、EBU R128 响度、可选片尾音量与 16 宫格总览 |

### 3. Remotion 4 起手参考组件 (`resources/remotion-kit/src/components/`)
> 以下 10 个组件是经过排雷验证的**起手参考积木**，鼓励针对每期内容随意改写、拆组或现写全新自定义组件：
- `StageCanvas.tsx`（摄影棚微点阵底布与色调变量）、`ArollTheaterStage.tsx`（角色舞台与边缘渐变融合）
- `SpatialVideoFrame.tsx`（含多段独立 `<Sequence>` 切片与无偏移 `transform` 局部放大）、`WebcamPip.tsx`（口播小窗容器）
- `IpHostOverlay.tsx`（角标贴纸与气泡容器）、`ScoreboardBanner.tsx`（动态对比横幅）、`ScanBrackets.tsx`（视觉框选高亮）
- `ChapterCard.tsx`（章节过渡卡）、`Transitions.tsx`（过渡效果集）、`EditorialSubtitle.tsx`（双色高对比字幕条）
- 附带 11 枚起步音效（`resources/sfx/`）与可选片尾接入说明（[`resources/outro/README.md`](./resources/outro/README.md)）

</details>

---

## 🚀 快速安装

### 方式一：`skills` CLI 一键安装（推荐）

```bash
npx -y skills add Yuuhann1999/yuuhann-video-studio --global
```

如果不希望使用软链接，可加上 `--copy`：

```bash
npx -y skills add Yuuhann1999/yuuhann-video-studio --global --copy
```

### 方式二：手动克隆到全局 Skills 目录

<table>
<tr>
<td width="50%" valign="top">

**Codex / 通用 `.agents`**

```bash
git clone https://github.com/Yuuhann1999/yuuhann-video-studio.git ~/.codex/skills/yuuhann-video-studio
```

</td>
<td width="50%" valign="top">

**Claude Code**

```bash
git clone https://github.com/Yuuhann1999/yuuhann-video-studio.git ~/.claude/skills/yuuhann-video-studio
```

</td>
</tr>
</table>

---

## 💬 使用示例

### 场景 1 · 从零制作内容驱动的科普 / 评测视频（含 Edge-TTS 与按需生图）

```text
用 yuuhann-video-studio 帮我围绕「xxx 工具实测」做一条 3 分钟左右的视频。
先写自然口语化的口播稿并用内置 Edge-TTS（zh-CN-YunxiNeural）生成配音和时间轴；
视觉上不要套固定模板，一切排版、动效、B-roll 节奏和音效按这段内容的重点来设计——
遇到真机网页交互就做 30fps 实录，需要新的角色动作或情境插画时直接用生图工具现画，最后用 Remotion 合成并跑完质检。
```

### 场景 2 · 将原始长录屏 / 真人口播重剪为高节奏成片

```text
用 yuuhann-video-studio 帮我重剪这条原始长视频 raw-capture.mp4。
先跑词级转录，剪掉前面铺垫废话、停顿和口误；提取核心对比结果放到开头做 Hook；
用干净的原生演示界面替换掉模糊录屏片段，自动稳裁缩放摄像头小窗，按内容节奏补充自定义信息图解并完成音画质检。
```

---

## 🙏 致谢与开源协议

- A/B-roll 双轨方法论与内容导演思路致敬 **xilo（[`@xilo2991`](https://x.com/xilo2991/status/2091071218963411453)）**
- 免费神经语音配音能力基于开源 [`rany2/edge-tts`](https://github.com/rany2/edge-tts) 驱动
- [`resources/sfx/`](./resources/sfx/) 内 11 枚起步音效来源于 [`Vincentwei1021/video-shotcraft`](https://github.com/Vincentwei1021/video-shotcraft)（Apache License 2.0，详见 [`resources/sfx/ATTRIBUTION.md`](./resources/sfx/ATTRIBUTION.md)）
- 代码与文档基于 [MIT License](./LICENSE) 开源；附带示范角色素材包欢迎用于个人视频创作与学习交流

<div align="center">
  <img src="docs/assets/cat-mascot.png" alt="示范角色小徽章" width="76">
  <p>Made by <a href="https://github.com/Yuuhann1999"><b>Yuuhann</b></a> · Build with taste, ship with content</p>
</div>
