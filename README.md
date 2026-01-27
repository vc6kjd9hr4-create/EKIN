# NotebookLM Watermark Remover

一键移除 NotebookLM 导出 PDF 和视频右下角的水印。

## 功能

- **PDF 去水印** - 用背景色覆盖水印，支持渐变背景
- **视频去水印** - 支持裁剪和覆盖两种模式

## 原理

NotebookLM 导出的内容在右下角有固定位置的水印，本工具：

1. 定位水印区域（右下角固定坐标）
2. 逐列采样水印上方的背景颜色（支持渐变背景）
3. 用采样的颜色覆盖水印，或裁剪掉水印区域

## 安装

```bash
# 安装所有依赖
pip install -r requirements.txt

# 或分别安装
pip install PyMuPDF          # PDF 处理
pip install opencv-python    # 视频处理
```

---

## PDF 去水印

### 基本用法

```bash
python notebooklm_watermark_remover.py your_file.pdf
```

输出文件会自动命名为 `your_file_nowatermark.pdf`

### 指定输出文件名

```bash
python notebooklm_watermark_remover.py input.pdf output.pdf
```

### 批量处理

```bash
# Linux/Mac
for f in *.pdf; do python notebooklm_watermark_remover.py "$f"; done

# Windows PowerShell
Get-ChildItem *.pdf | ForEach-Object { python notebooklm_watermark_remover.py $_.Name }
```

---

## 视频去水印

### 基本用法

```bash
# 裁剪模式（默认）- 裁掉底部水印区域
python notebooklm_video_watermark_remover.py video.mp4

# 覆盖模式 - 用背景色覆盖水印
python notebooklm_video_watermark_remover.py video.mp4 --mode cover
```

### 模式说明

| 模式 | 说明 | 优点 | 缺点 |
|------|------|------|------|
| `crop` | 裁剪底部区域 | 干净彻底 | 视频高度略微减少 |
| `cover` | 用背景色覆盖 | 保持原尺寸 | 纯色/渐变背景效果最佳 |

### 示例

```bash
# 裁剪模式
python notebooklm_video_watermark_remover.py lecture.mp4

# 覆盖模式，指定输出文件
python notebooklm_video_watermark_remover.py lecture.mp4 clean.mp4 --mode cover

# 简写
python notebooklm_video_watermark_remover.py lecture.mp4 -m cover
```

---

## 配置调整

如果水印没有完全覆盖，可以修改脚本开头的参数：

### PDF 脚本参数

```python
WATERMARK_WIDTH = 130   # 水印宽度
WATERMARK_HEIGHT = 35   # 水印高度
MARGIN_RIGHT = 10       # 距右边距离
MARGIN_BOTTOM = 10      # 距底部距离
```

### 视频脚本参数

```python
WATERMARK_WIDTH = 150   # 水印宽度
WATERMARK_HEIGHT = 40   # 水印高度
MARGIN_RIGHT = 10       # 距右边距离
MARGIN_BOTTOM = 10      # 距底部距离
```

---

## 注意事项

- 本工具仅用于移除您自己创建的 NotebookLM 文档水印
- 请遵守相关服务条款和版权法规
- 如果水印位置或大小有变化，可能需要调整脚本中的配置参数
