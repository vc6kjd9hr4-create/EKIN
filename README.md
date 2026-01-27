# NotebookLM Watermark Remover

一键移除 NotebookLM 导出 PDF 右下角的水印。

## 原理

NotebookLM 导出的 PDF 在右下角有固定位置的水印，本工具：

1. 定位水印区域（右下角固定坐标）
2. 逐列采样水印上方的背景颜色（支持渐变背景）
3. 用采样的颜色绘制矩形覆盖水印

## 安装

```bash
# 安装依赖
pip install -r requirements.txt

# 或者直接安装 PyMuPDF
pip install PyMuPDF
```

## 使用方法

### 基本用法

```bash
python notebooklm_watermark_remover.py your_file.pdf
```

输出文件会自动命名为 `your_file_nowatermark.pdf`

### 指定输出文件名

```bash
python notebooklm_watermark_remover.py input.pdf output.pdf
```

## 示例

```bash
# 处理单个文件
python notebooklm_watermark_remover.py my_notebook.pdf

# 批量处理（Linux/Mac）
for f in *.pdf; do python notebooklm_watermark_remover.py "$f"; done

# 批量处理（Windows PowerShell）
Get-ChildItem *.pdf | ForEach-Object { python notebooklm_watermark_remover.py $_.Name }
```

## 注意事项

- 本工具仅用于移除您自己创建的 NotebookLM 文档水印
- 请遵守相关服务条款和版权法规
- 如果水印位置或大小有变化，可能需要调整脚本中的配置参数

## 配置调整

如果水印没有完全覆盖，可以修改脚本开头的参数：

```python
WATERMARK_WIDTH = 130   # 水印宽度
WATERMARK_HEIGHT = 35   # 水印高度
MARGIN_RIGHT = 10       # 距右边距离
MARGIN_BOTTOM = 10      # 距底部距离
```
