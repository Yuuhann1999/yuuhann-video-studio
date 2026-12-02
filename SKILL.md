---
name: yuuhann-video-studio
description: >-
  根据选题、口播稿或原始录屏制作和重剪 A/B-roll 视频。支持长口播精剪、真实交互录屏、Edge-TTS 配音、按需生图、Remotion 动效和成片质检。完整成片可配套交付 3:4 与 4:3 封面、发布标题与简介。
---

# Yuuhann Video Studio · 内容驱动的双轨 AI 视频导演引擎

结合 **xilo（[`@xilo2991`](https://x.com/xilo2991)）知识类视频 A/B-roll 导演方法论**、**微软 Edge-TTS 一站式免费配音**、**按需 AI 生图角色系统** 与 **Remotion 动效工程避坑实践**，让 Agent 从选题想法或长篇原始录屏出发，独立完成高完成度的视听成片。

---

## 核心宗旨：以内容为主，定审美、不定模板

> **第一准则：一切版式、动效、镜头语言、音效与节奏，必须服务于本期视频的具体内容，而不是反过来把内容塞进固定模板。**

- **可以跨视频定下来的风格锚点**（让频道/系列具有高辨识度）：
  - 色彩与光影基调（如浅色摄影棚暖纸 `#F6F4F0` + 黑曜石玻璃 `#090C14`，或按用户需求定制品牌色）；
  - 角色造型一致性与细腻描边质感；
  - 高可读性排版、真机满帧实录、声画精准同步与播前质检门槛。
- **每期必须随内容重新设计、绝不千篇一律的部分**：
  - **视觉结构与版式**：适合左右对比就分屏，适合架构讲解就画动态 SVG 连线，适合实操沉浸就直接全屏特写，不重复复制同一种卡片/标题摆法；
  - **动效语言与转场**：根据情绪与信息类型定制动效隐喻（如数据流、进度演变、弹簧切换、代码高光、光斑/硬切），拒绝机械轮播固定特效；
  - **B-roll 与角色出场比例**：需要真人/角色情绪过渡或讲故事时给 A-roll 舞台，需要硬核实操或密集论证时就把大屏全权让给 B-roll；
  - **配音音色、语速与配乐密度**：根据话题氛围选配语速与 BGM/音效点缀，不为“凑热闹”乱插音效。

---

## 第一步 · 判别生产通道

收到创作请求后，直接根据输入素材形态进入对应工作流（非关键偏好按最佳实践自动决策，减少无效追问）：

| 通道 | 输入形态 | 核心产出链路 |
| :--- | :--- | :--- |
| **Lane A · 从零创作** | 主题 / 一句话想法 / 草稿 / 文案 | 口语化润色文案 → 内置 [`scripts/generate-tts.py`](./scripts/generate-tts.py)（或自选/专属音色 TTS）合成人声与毫秒时间轴 → 按内容编制 A/B-roll 导演表 → 实录真实网页/软件 B-roll + 按需调用生图工具补全新角色/插画 → 自由编写 Remotion 工程并渲染质检 → 交付双比例封面与发布文案 |
| **Lane B · 带人物小窗长录屏重剪** | 原始长录屏 / 真人口播视频（如 Screen Studio `.mp4`） | 详见 [**screen-recording-recut-guide.md**](./references/screen-recording-recut-guide.md)：`faster-whisper` 词级 ASR + 10ms RMS 波形自动去气口与压停顿（`1.25x` 保调，音/屏/小窗三轨锁帧）→ `stabilize-pip.py`（支持圆形/圆角方形）提取防跳动真人小窗 → 按「留原屏 / 切极简动效 B-roll」矩阵切镜 + 四区不打架穿插小猫 IP → 全段试听 + Remotion 包装质检 → 交付双比例封面与发布文案 |
| **Lane C · 局部升级 / 扩展** | 已有视频工程需加新镜头或改视觉 | 保留既有主时间轴，补充新实录、调用生图生成契合新剧情的角色动作或定制新 Remotion 动效段落并复核抽帧（按需同步更新封面） |

---

## 七阶段端到端导演执行流程

按需查阅 `references/` 下对应专章（渐进式读取，不必一次性背下所有规范）：

### 阶段 1 · 内容解构与开场策略
- 先理清这期视频最核心的观点、受众痛点与证据链路。
- 决定最抓人的开场方式：实测/评测类可将最具冲击力的对比结论或现象前置为 **0–12 秒 Cold Open**；教程或叙事类也可用真实问题场景快速入题，**避免前几分钟漫无目的地铺垫或寒暄**。
- 根据内容体裁与发布平台确定画幅与信息密度：**40–60 秒快讯 / 观点 / 单点技巧类默认采用 `1080×1920 @ 30fps` 竖屏**，**2 分钟以上深度科普 / 原理拆解 / 宽屏实测采用 `1920×1080 @ 30fps` 横屏**；排版坚持**极简少字**，能省则省，去掉非必要副标题、装饰小字与遥测标签，只保留核心主词、关键数字、真实画面与安全区字幕。

### 阶段 2 · 口播定稿与声学真值（Audio Ground Truth）
- 详见 [audio-qa-checklist.md](./references/audio-qa-checklist.md) 与 [voiceover-edge-tts.md](./references/voiceover-edge-tts.md)。
- **Lane A（无现成录音）**：
  - 将文案打磨成自然口语短句，结束方式按该期主题与创作者习惯灵活收束（不强制固定口号）。
  - 直接运行内置 [**`scripts/generate-tts.py`**](./scripts/generate-tts.py)（基于免费微软 Edge-TTS，支持 `zh-CN-YunxiNeural` 云希等 300+ 中外音色，零 API Key）整篇一次性输出归一化人声 `narration.mp3` + 行级对齐 `timing.json` + `.srt`；也可随时替换为任意真人干声或外部配音。
- **Lane B（带人物小窗的长录屏/口播，完整方法见 [screen-recording-recut-guide.md](./references/screen-recording-recut-guide.md)）**：
  - 用 `faster-whisper` 生成词级时间戳 JSON，配合 [edl-cutter-template.py](./scripts/edl-cutter-template.py) 执行**文稿逐字去重顺句 + 10ms RMS 波形能量边界贴合与句内 `≥0.22s` 死寂自动压缩**（人声、全屏录屏、人物小窗三轨锁帧同步裁切，`1.25x` 保音高 + `12ms/14ms qsin` 余弦微渐变 + 分段 `-16 LUFS` 归一）。
  - **进入 Remotion 渲染前必须逐段亲耳检查全部场景人声 MP3**，二次切除句内残留 `"嗯"` 与微卡顿，确认丝滑自然。

### 阶段 3 · 内容驱动的导演分镜编排表
- 完整方法见 [xilo-ab-roll-director.md](./references/xilo-ab-roll-director.md)。
- 在写视觉代码之前，先按**完整语义段**规划 A-roll（情绪/观点/角色与人设表达）与 B-roll（实录操作/数据对比/定制动效图解）的配合逻辑：
  - 警惕连续多个纯静态念稿镜头或无意义的文字翻页 PPT；
  - 每一镜优先思考：**观众听这句时，什么真实画面或动态结构演变能让核心意思不用解释一眼看懂？**
  - 让视觉节奏（每镜时长、切镜频率、动效强度）服从台词重音与逻辑转折。

### 阶段 4 · 按需生成角色视觉与真机 B-roll 实录
- **原创角色 IP 与按需生图**（详见 [ip-character-guide.md](./references/ip-character-guide.md)）：
  - 本 Skill 内置了一组 **16 张示范角色资产**（[`resources/ip/`](./resources/ip/)：2 张三视图/定妆母版、6 枚透明底反应贴纸、8 张横版场景）可供直接开箱试用或参考。
  - **核心原则——不要被存量图局限**：当文案出现了**全新动作、特定道具交互、情绪反转或专属隐喻场景**时，主动使用环境提供的生图工具（如 Codex Image Generation）生成新场景或新动作贴纸。
  - 生新图时使用「**三视图 + 原定妆照 + 最接近场景参考**」三锚点锁定形象一致性，并要求画面内**零文字/零水印**；新生成白底贴纸配合 [cutout-stickers.py](./scripts/cutout-stickers.py) 保留白毛与白色高亮精抠。
- **真机 B-roll 录制与带小窗录屏预处理**：
  - 涉及网页或前端效果演示，使用 Playwright / Puppeteer 按镜头实际帧数以 **`1.0x 30fps`** 真机实录交互与状态变化，杜绝假截图拼凑；
  - 带真人小窗的长录屏重剪（Lane B）：先单帧实测大小窗像素包围盒，再按 [screen-recording-recut-guide.md](./references/screen-recording-recut-guide.md) 跑 `stabilize-pip.py --shape circle|squircle` 消除白边/投影与大小跳动；**演示开源仓库、真实页面或实操时保留原录屏（只叠极简浮动胶囊与右下小猫贴纸，绝不盖死页面），仅在静态纯概念/盘点段落切出极简 B-roll 动效并挂载左下真人圆窗**。

### 阶段 5 · 自由编排 Remotion 工程与静帧闸门
- 详见 [remotion-design-system.md](./references/remotion-design-system.md)。
- [`resources/remotion-kit/`](./resources/remotion-kit/) 提供 10 个已排雷的参考组件（画布、IP 舞台、桌面视口、小窗、记分横幅、框选追踪、章卡、转场、字幕）与 [`resources/sfx/`](./resources/sfx/) 11 枚起步音效。
- **使用方式**：把它们作为**可改写、可拆分、可丢弃重建的工程积木**，鼓励针对每期内容现写专属动效图解、定制 SVG 运动与贴合场景的版式组合；若工作区配置了品牌片尾素材，默认按画幅自动匹配接入（详见 [audio-qa-checklist.md](./references/audio-qa-checklist.md) 与 [resources/outro/README.md](./resources/outro/README.md)）。
- **渲染前强制闸门**：跑通 `npx tsc --noEmit` → 抽取覆盖各独特版式与特写状态的静态关键帧（`npx remotion still`）→ **用 `read_file` 逐张目检排版呼吸、清晰度与零误遮挡后，再启动全片渲染**。

### 阶段 6 · 成片渲染与客观质检交付
- 渲染全清成片（如 `--codec=h264 --crf=17 --pixel-format=yuv420p`）后，执行 [verify-render.sh](./scripts/verify-render.sh)：
  ```bash
  bash scripts/verify-render.sh "<rendered.mp4>" [MAIN_END_SEC]
  ```
- 确认输出 `ZERO_BLACK_GAPS`、流规格与 `ebur128` 响度（`-21` 至 `-14 LUFS`，真实峰值 `< -1.0 dBFS`）正常，并通过 `read_file` 检查自动生成的 `verify-contact-sheet.jpg` 16 宫格总览后再进入封面交付。

### 阶段 7 · 双比例封面与发布文案
- 完整创作或重剪通过成片验收后，默认交付 `封面方案/cover_3x4.png`、`封面方案/cover_4x3.png` 及发布标题、简介和话题标签。用户指定的交付范围、平台与尺寸优先。局部剪辑仅在需要时更新封面。
- 在 Codex 中使用内置 Image Generation。其他 Agent 使用其环境提供的生图能力。参考本期成片、频道配色和适用的[封面参考图](./resources/cover-refs/)，按两个画幅重新组织信息。
- 核验成图比例、标题文字与数字。使用示范角色时一并检查单侧配饰和光标造型。抖音向备选标题默认控制在 30 字以内。详见[封面设计指南](./references/cover-design-guide.md)。

---

## 工程避坑底线（护栏技术，不限制创意）

以下规则只守护浏览器渲染、Remotion 编译与音画同步底层稳定性：

1. **禁止 `<OffthreadVideo>` 使用 `< 1.0x` 慢放**：永远以目标时长足帧录制或预先平滑重采样，组件中保持 `playbackRate={1}`，防止指针和动画掉帧卡顿。
2. **同一视频窗口切多段时光流，必须独立嵌套 `<Sequence>`**：切换片段时间点时不要直接改未重挂载视频的 `startFrom`，以免时间累加漂移。
3. **局部特写放大用 `transform: scale(...) translate3d(...)`**：避免在 Chromium 无头渲染里使用 CSS `zoom` 导致位移错算与标题裁切。
4. **存在前置过场/章卡时精确扣减帧偏移**：对应章节人声与中途切入小窗的 `startFrom` 需减去前置章卡帧数，确保音画口型完全对齐。
5. **窄列多栏内嵌 `16:9` 画面使用 `contain`**：对比多套横屏页面或幻灯片时优先保持 `aspectRatio: "16 / 9"` 与 `contain`，不要硬裁切掉左右关键内容。
6. **单边不对称角色资产禁止 `flipX`**：示范角色等具备单耳饰或固定单侧特征的素材，在所有镜头里始终保持 `flipX={false}`；若有角色与真人小窗共存方案，不同时在同一角落同框打架（左下真人小窗、底部居中字幕、右下小猫贴纸、中右主舞台）。
7. **禁止在条件分支或 `.map()` 内调用 Remotion/React Hook**：不要在 `{cond ? ... : null}` 或 `.map()` 里调用内部含 `useCurrentFrame()/useVideoConfig()` 的辅助 Hook（会触发生产渲染 `React error #310`）；统一在组件顶层读取 `f` 与 `fps` 后使用纯函数 `sprAt(f, fps, delay, cfg)`。
8. **卡片/手机框内嵌套 `<Sequence>` 必须给父容器加 `position: "relative"`**：防止 `<Sequence>` 默认全屏 `AbsoluteFill` 撑破媒体框盖住底部文字；字幕胶囊容器必须显式设置 `color: "#FFFFFF"`，避免无高亮词时回落黑字。

---

## 内置文件与工具索引

- **方法论与指南 (`references/`)**：
  - [xilo-ab-roll-director.md](./references/xilo-ab-roll-director.md) —— 内容驱动的 A/B-roll 导演编排方法
  - [screen-recording-recut-guide.md](./references/screen-recording-recut-guide.md) —— 带人物小窗的长录屏重剪全流程（10ms 波形去气口、圆形/方形小窗提取稳裁、留原屏 vs 切动效 B-roll 决策矩阵、四区不打架 IP 穿插法）
  - [voiceover-edge-tts.md](./references/voiceover-edge-tts.md) —— 微软 Edge-TTS 免费神经语音配音参数与音色速查
  - [ip-character-guide.md](./references/ip-character-guide.md) —— 原创角色一致性、Codex 三锚点按需生图与示范资产清单
  - [remotion-design-system.md](./references/remotion-design-system.md) —— 审美锚点、反模板编排指南与 Remotion 底层避坑
  - [audio-qa-checklist.md](./references/audio-qa-checklist.md) —— 双通道声音处理、配乐闪避原则与双阶段质检标准
  - [cover-design-guide.md](./references/cover-design-guide.md) —— Codex Image Generation 频道双比例封面（3:4 & 4:3）规范、内置参考库与 ≤30 字抖音标题指南
- **可执行脚本 (`scripts/`)**：
  - [generate-tts.py](./scripts/generate-tts.py) —— 基于 Edge-TTS + FFmpeg 的免费配音、SRT 与行级 `timing.json` 生成器
  - [edl-cutter-template.py](./scripts/edl-cutter-template.py) —— 10ms RMS 波形自动去气口 + 音/屏/小窗三轨锁帧同步精剪与时间轴编译模板
  - [stabilize-pip.py](./scripts/stabilize-pip.py) —— Screen Studio 录屏大小切换小窗自动逐帧检测与稳裁工具（支持 `--shape circle|squircle`）
  - [cutout-stickers.py](./scripts/cutout-stickers.py) —— 外缘洪水填充白底贴纸精抠脚本（保留白色高光与毛发）
  - [verify-render.sh](./scripts/verify-render.sh) —— 成片规格、黑帧、LUFS 响度与 16 宫格总览一键质检脚本
- **内置视觉参考资产 (`resources/`)**：`resources/ip/`（16 张原创小猫资产）、`resources/cover-refs/`（4 张 3:4 & 4:3 频道封面参考母版）、`resources/remotion-kit/`（10 个 Remotion 参考积木）、`resources/sfx/`（11 枚音效）
- **常见联动扩展**：`google-flow-music`（定制无版权纯音乐 BGM）/ `voxcpm-tts`（经授权的频道专属音色）/ `ego-browser`（真实网页录制与资料采风）
