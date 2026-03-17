# Meeting Minutes Skill

Claude Code 会议纪要整理技能，自动将录音、草稿文本或图片转化为结构化的会议纪要Word文档。

## 功能特性

- **录音转文字**：使用 Whisper 本地模型处理音频文件（mp3, wav, m4a, flac, ogg）
- **图片OCR识别**：从白板照片、演示文稿截图中提取文字
- **自动内容提取**：识别会议基本信息、讨论要点、决议事项
- **行动项识别**：自动提取待办事项、责任人、截止时间
- **标准商务格式**：输出结构化的Word文档

## 安装

### 安装 Skill

```bash
# 下载 .skill 文件后，放入 Claude Code 的 skills 目录
cp meeting-minutes.skill ~/.claude/skills/
```

### 安装依赖

```bash
# 音频转文字（必需）
pip install openai-whisper

# OCR（选择其一，推荐 PaddleOCR）
pip install paddleocr      # 中文效果好
pip install easyocr        # 多语言支持
pip install pytesseract    # 需额外安装 Tesseract OCR

# Word文档生成（必需）
pip install python-docx
```

## 使用方法

### 录音转会议纪要

```
帮我整理这个会议录音 meeting.mp3
```

### 草稿整理

```
这是一份会议记录草稿，帮我整理成正式纪要
[粘贴或上传草稿文本]
```

### 图片处理

```
这是我拍的会议白板照片，提取内容生成纪要
[上传图片]
```

## 目录结构

```
meeting-minutes/
├── SKILL.md                    # Skill 主文档
├── scripts/
│   ├── transcribe_audio.py     # Whisper 录音转文字脚本
│   └── ocr_image.py            # 图片 OCR 识别脚本
└── references/
    └── template.md             # 会议纪要模板参考
```

## 输出格式

生成的会议纪要包含以下部分：

1. 会议基本信息（主题、时间、地点、主持人等）
2. 参会人员
3. 会议议程
4. 讨论内容（按议题组织）
5. 会议决议
6. 行动项（责任人、截止时间）
7. 下次会议安排
8. 附件

## 许可证

MIT License
