---
name: meeting-minutes
description: 会议纪要整理技能。处理录音文件、会议纪要草稿或图片，自动提取内容生成结构化会议纪要，输出Word文档。支持：(1) 录音转文字（Whisper本地模型）(2) 图片OCR提取文字 (3) 自动识别要点和行动项 (4) 标准商务格式输出。触发场景：用户提供录音文件需要转写、需要整理会议纪要、生成会议记录、提取行动项、"整理会议纪要"、"生成会议记录"、"会议笔记"。
---

# 会议纪要整理技能

将录音、草稿文本或图片转化为结构化的会议纪要Word文档。

## 工作流程

```
输入识别 → 内容提取 → 结构化整理 → 生成Word文档
```

### Step 1: 输入识别与处理

根据输入类型选择处理方式：

**录音文件** (mp3, wav, m4a, flac, ogg等)：
```bash
python ~/.claude/skills/meeting-minutes/scripts/transcribe_audio.py <audio_file> [--model base|small|medium|large]
```
- 默认使用 `base` 模型，平衡速度和准确性
- 中文录音建议指定 `--language zh`
- 输出转写文本用于后续处理

**图片文件** (jpg, png, jpeg等)：
```bash
python ~/.claude/skills/meeting-minutes/scripts/ocr_image.py <image_file> [--backend auto|paddleocr|easyocr|pytesseract]
```
- 自动选择最佳OCR后端
- 适用于白板照片、演示文稿截图等

**文本草稿**：
- 直接读取文本内容进行处理

### Step 2: 内容分析与提取

从转写/提取的文本中识别：

1. **会议基本信息**
   - 会议主题
   - 时间、地点
   - 参会人员
   - 主持人、记录人

2. **讨论要点**
   - 按议题组织
   - 提取关键观点
   - 保留重要细节

3. **决议事项**
   - 明确的决策结论
   - 表决结果（如有）

4. **行动项**
   - 具体任务描述
   - 责任人
   - 截止时间
   - 配合人/交付物

### Step 3: 生成结构化纪要

按照标准商务格式组织内容，参考 `references/template.md` 中的模板结构：

```
一、会议基本信息
二、参会人员
三、会议议程
四、讨论内容
五、会议决议
六、行动项（待办事项）
七、下次会议安排
八、附件
```

### Step 4: 输出Word文档

使用 python-docx 生成格式化的 .docx 文件：

```python
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()
# 设置文档样式
# 添加内容
doc.save('会议纪要_YYYYMMDD.docx')
```

## 依赖安装

```bash
# 音频转文字
pip install openai-whisper

# OCR（任选其一或多个）
pip install paddleocr  # 推荐，中文效果好
pip install easyocr
pip install pytesseract  # 需额外安装 Tesseract OCR

# Word文档生成
pip install python-docx
```

## 使用示例

**录音转会议纪要：**
```
用户：帮我整理这个会议录音 [meeting.mp3]
→ 自动转写 → 提取要点 → 生成会议纪要.docx
```

**草稿整理：**
```
用户：这是一份会议记录草稿，帮我整理成正式纪要
[粘贴或上传草稿文本]
→ 分析结构 → 补充完善 → 生成会议纪要.docx
```

**图片处理：**
```
用户：这是我拍的会议白板照片，提取内容生成纪要
[whiteboard.jpg]
→ OCR识别 → 整理内容 → 生成会议纪要.docx
```

## 行动项提取规则

识别以下关键词组合：
- 责任人标识：由...负责、@...、请...跟进
- 时间标识：在...之前、本周内、下周五前、月底前
- 动作标识：完成、提交、准备、协调、组织、确认、跟进

输出格式：
| 序号 | 任务内容 | 责任人 | 配合人 | 完成期限 | 状态 |
