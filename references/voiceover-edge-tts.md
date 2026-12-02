# 微软 Edge-TTS 免费神经语音配音指南

无真人出镜或需要快速制作清晰口播成片时，本 Skill 直接内置了便携脚本 [`scripts/generate-tts.py`](../scripts/generate-tts.py)，基于开源 Python 库 **`edge-tts`** 调用微软 Edge 神经语音服务——**零 API Key、支持 300+ 语种与音色、自动输出对齐到毫秒的 `timing.json` 与 `.srt` 字幕**。

---

## 一、环境准备（首次仅需 1 分钟）

```bash
pip install edge-tts
# macOS 确保已安装 ffmpeg：
brew install ffmpeg
```

> 若你的本机已单独安装过独立 `edge-tts` Skill 虚拟环境（如 `~/.agents/skills/edge-tts/.venv/bin/python`），也可直接用该 Python 解释器调用 [`scripts/generate-tts.py`](../scripts/generate-tts.py)，无需重复安装依赖。

---

## 二、常用命令速查

### 1. 查看全部可用语音
```bash
python3 scripts/generate-tts.py --list-voices --filter zh-CN
python3 scripts/generate-tts.py --list-voices --filter en-US
```

### 2. 单句试听测试
```bash
python3 scripts/generate-tts.py \
  "先看最终成片效果，再看一步步怎么实现。" \
  --voice zh-CN-YunxiNeural --rate +18% --normalize \
  -o test-voice.mp3
```

### 3. 长文案整篇生成 + 行级 `timing.json`（推荐工作流）
将口播文案按行整理进 `script.txt`（每行 1 句自然口播，约 8–25 字），执行 `--by-line` 模式：
```bash
python3 scripts/generate-tts.py \
  --text-file script.txt --by-line \
  --voice zh-CN-YunxiNeural --rate +20% --gap 0.14 --normalize \
  --srt narration.srt \
  --timing-json timing.json \
  -o narration.mp3
```
说明：
- `--by-line` 会保留每一行与 `timing.json` 一一对应，并基于每句真实 `ffprobe` 时长 + `--gap` 精确拼接，不会随全片变长产生时间轴漂移。
- `--normalize` 会统一应用 `loudnorm=I=-16:TP=-1.5:LRA=9`，避免不同段落音量忽大忽小。
- `--format wav` 可直接导出 `48 kHz 单声道 WAV`，适合继续送入其他后期链路。

### 4. 英文缩写双轨写法与紧节奏修剪（实测避坑）
- **双轨文本防误读**：Edge-TTS 中文音色（如云希）直读部分英文缩写易变形（如 `CAD` 易读成 `cat`、`MoE` 易读成 `mō`、`0.5B` 易读成 `0.5 币`、`<defs>` 易直读成字母）。建议配音文本与字幕文本分离：配音稿写 `C A D`、`M O E`、`五亿参数`、`DeepSeek O C R`、`M I T`、`代码定义区`，屏幕字幕仍显示标准的 `CAD`、`MoE`、`0.5B`、`DeepSeek-OCR`、`MIT`、`<defs>`。
- **防吞尾音**：为快讯或紧凑科普压缩句间空白时，`silenceremove` 尾端阈值建议用 `-50dB` 并保留 `40–55ms` 缓冲再做 `12–15ms` 淡出，避免切掉句末轻声字。

---

## 三、常用音色与语速建议

| 音色 ID | 音色特点 | 适合内容类型 | 推荐 `--rate` |
| :--- | :--- | :--- | :--- |
| `zh-CN-YunxiNeural`（云希） | 年轻、清爽、明亮男声 | AI 工具评测、技术科普、产品实操解说 | `+15% ~ +25%` |
| `zh-CN-YunjianNeural`（云健） | 沉稳、有磁性、略低沉男声 | 深度分析、商业案例、纪录片质感旁白 | `+8% ~ +15%` |
| `zh-CN-YunyangNeural`（云扬） | 专业、稳重、新闻播报感 | 正式发布介绍、客观数据解读 | `+5% ~ +12%` |
| `zh-CN-XiaoxiaoNeural`（晓晓） | 温暖、自然、高通用女声 | 泛科普、工作流讲解、亲和型叙述 | `+8% ~ +15%` |
| `zh-CN-XiaoyiNeural`（小依） | 轻快、活泼、年轻女声 | 轻工具种草、短平快技巧合集 | `+12% ~ +20%` |
| `en-US-AndrewNeural` / `en-US-AriaNeural` | 自然美式男女声 | 英文演示视频、国际开源项目发布 | `+5% ~ +15%` |

> **语速不是死数字，应服务于内容气质**：信息密集实测可提到 `+20% ~ +25%`；偏设计欣赏、叙事思辨的内容放缓至 `+8% ~ +15%` 更耐听。

---

## 四、使用边界与按需替换方案

1. **适用定位**：Edge-TTS 适合高性价比、零门槛的清晰口播、双语讲解与批量试配；它**不支持声线克隆**，也**不保证付费版 Azure Speech 的 `sad` / `angry` / `whisper` 情绪标签**。
2. **商业许可提示**：免费 Edge 语音通道受微软服务条款约束，如有大规模商业发行需求，请自行确认相关条款或切换为正式授权语音服务。
3. **随时无缝替换**：本 Skill 只依赖标准的 `narration.mp3` + `timing.json`，你可以随时将配音替换为**真人录音 + `faster-whisper`**、或 **ElevenLabs / Fish Audio / Azure Speech / VoxCPM / GPT-SoVITS**，后续分镜、动效与质检流程完全通用。
