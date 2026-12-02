# 声音工程、配乐设计、片尾衔接与交付质检清单

好视频一半靠声音节奏撑住。声音与音效同样遵循**“以内容气质为核心、不硬套公式”**：这里给出可依赖的工程基准与验收防线，具体音色、语速、BGM 情绪和音效密度完全由单期内容决定。

---

## 一、双通道人声来源与处理规范

### 通道 A：AI 配音 / 从文案直接成片（免费 Edge-TTS 或任意 TTS）
1. **内置零门槛工具 —— 微软 Edge-TTS**（完整使用文档见 [`voiceover-edge-tts.md`](./voiceover-edge-tts.md)）：
   - 直接运行 [`scripts/generate-tts.py`](../scripts/generate-tts.py)，支持 **`zh-CN-YunxiNeural`（云希）**、**`zh-CN-YunjianNeural`（云健）**、**`zh-CN-XiaoxiaoNeural`（晓晓）** 及 300+ 中外语种神经语音，免 API Key，可自动输出对齐的 `narration.mp3` + `timing.json` + `.srt`。
   - 示例：
     ```bash
     python3 scripts/generate-tts.py \
       --text-file script.txt --by-line \
       --voice zh-CN-YunxiNeural --rate +20% --gap 0.14 --normalize \
       --srt narration.srt --timing-json timing.json -o narration.mp3
     ```
2. **其他可选语音源**：如果项目追求特定真人声线或情感演绎，随时替换为真人干声录音、**VoxCPM / GPT-SoVITS / ElevenLabs / Fish Audio / 火山豆包语音 / Azure Speech**。只要最终产物是干净人声音频与时间轴文件，后续剪辑与 Remotion 流程完全一致。
3. **防音色断层**：同一条片子避免按单句分批用不同接口/音量拼接；统一开启响度归一化（如 `loudnorm=I=-16:TP=-1.5:LRA=9`）。

### 通道 B：真人原声 / 长录屏重剪（EDL + `faster-whisper`）
1. 跑 `faster-whisper` 导出词级时间戳 JSON。
2. 参照 [`scripts/edl-cutter-template.py`](../scripts/edl-cutter-template.py) 按语义与气口剪辑：
   - 可按内容节奏设定自然倍速（常见信息密集实测为 `1.15x – 1.25x`，保留音高 `atempo`），干脆去掉废话、卡壳、重说与漫长等待；
   - 推荐基础人声处理链：`highpass=f=85,acompressor=threshold=-20dB:ratio=2.8:attack=5:release=60`；
   - **拼接点微淡入淡出**（首约 `10ms`、尾约 `12ms`），彻底消除剪辑“咔哒”爆音。
3. **声学硬校验**：凡在两句话之间做过补词、跨句缝合的音频段落，在进 Remotion 渲染前务必实际回放试听衔接处（例如用 `read_file` 或本地播放器抽听），确认语气自然、没有吞尾音。

---

## 二、因片制宜的 BGM 与音效（不机械铺满）

1. **BGM 适配内容情绪，而不绑定固定曲风**：
   - 技术对比 / 高密度拆解可用轻快电子科技节拍；工具教程或工作流展示适合干净清爽的低存在感节拍；深度思考、设计审美或故事类内容更适合温和舒缓甚至留白纯人声段；
   - 可使用任意版权合规自有曲库，或配合 `google-flow-music` 等工具生成原创无版权纯音乐。若来源为带封面流的 `.wav`，合入前执行 `ffmpeg -i bgm.wav -vn -b:a 192k bgm.mp3` 剥离封面图流。
2. **人声与 BGM 平衡配比（防「BGM 过小、人声过突兀」）**：
   - 推荐平衡基准：**人声音轨 `0.88`**，有人声口播时 **BGM 稳在 `0.24 – 0.26`**（避免跌到 `0.10` 以下导致手机外放几乎听不见节奏）；
   - 开场视觉冲击、无口播转场或结尾收束段，BGM 可顺滑上浮至 **`0.28 – 0.31`**；
   - 进入品牌片尾前约 `20–26 帧` 内线性淡出归零，确保与片尾提示音零冲突。
3. **灵活使用转场与点击音效（拒绝机械对齐固定模板）**：
   - [`resources/sfx/`](../resources/sfx/) 内置 11 枚起步音效（click / impact / keyboard / pop / riser / sparkle / swoosh / whoosh），**按画面真实物理事件点缀，不必每切一次镜就硬放同一个 `whoosh`**；
   - Remotion 合入音频时如遇到 48kHz AAC 编码首帧 priming 延迟，可将 `SFX` 触发帧微调前移 `1 帧`（`AAC_PRIMING_OFFSET = 1`）。

---

## 三、品牌片尾挂载（按画幅自动匹配）

- 若项目或素材库配有固定品牌片尾，推荐按成片画幅自动匹配接入（切忌将 16:9 横版片尾硬拉伸进 9:16 竖屏，亦可使用 [`resources/outro/README.md`](../resources/outro/README.md) 提供的接入规范）：
  - **9:16 竖屏（`1080×1920`）**：优先挂载原生竖屏片尾；若竖屏片尾无音轨，可叠入统一的品牌提示音（`volume={0.95}`）；
  - **16:9 横屏（`1920×1080`）**：挂载原生横屏片尾及配套提示音。
- **挂载铁律**：
  1. 主 BGM 必须在切入个人片尾前数帧线性淡出归零，防止两段音乐冲突打架；
  2. 不要对自带音效的片尾视频组件误加 `muted`，保证片尾提示音完整响亮（`verify-render.sh` 峰值 `> -30 dB`）；
  3. 顶部进度条与底部字幕仅在正文区间挂载，切入片尾即自动隐藏。

---

## 四、两阶段自动化质检标准

### 阶段 1 · 渲染前静态帧抽检（`npx remotion still`）
1. 在渲染工程下先跑通 `npx tsc --noEmit`；
2. 抽取覆盖 **每个独特版式、关键对比画面、微距特写状态、角色/小窗同框位置与结尾过渡** 的静态帧（数量视片长与场景复杂度而定，通常 8–14 帧）；
3. 通过 `read_file` 逐张目检：**无文字溢出、无元素互相踩踏重叠、字符清晰不糊、角色头顶装饰或手部道具未被边框误裁**，确认通过再渲染全片。

### 阶段 2 · 全片导出后客观质检（[`scripts/verify-render.sh`](../scripts/verify-render.sh)）
渲染 H.264 成品（如 `--codec=h264 --crf=17 --pixel-format=yuv420p`）后执行：
```bash
bash scripts/verify-render.sh "<rendered.mp4>" [MAIN_END_SEC]
```
核验要点：
1. **流规格一致**：视频帧率恒定 CFR（如 `30/1`）、像素格式 `yuv420p`、音频 `48000 Hz` 立体声；
2. **零意外黑场**：主片区输出 `ZERO_BLACK_GAPS`；
3. **广播级响度安全**：积分响度推荐 `-21` 至 `-14 LUFS`，真实峰值 `< -1.0 dBFS` 不削波破音；
4. **若含片尾**：确认 `MAIN_END_SEC` 之后的片尾音轨未静音（`max_volume > -30 dB`）；
5. **总览复查**：用 `read_file` 打开自动生成的 `verify-contact-sheet.jpg` 总览图（及必要时抽听首尾音频片段），彻底无误再交付成片。
