#!/usr/bin/env python3
"""
NotebookLM Watermark Remover
移除 NotebookLM 导出 PDF 右下角的水印

原理：
1. 水印位于固定位置（右下角）
2. 逐列采样水印上方的背景颜色
3. 用采样的颜色覆盖水印区域

使用方法：
    python notebooklm_watermark_remover.py input.pdf [output.pdf]
"""

import sys
import fitz  # PyMuPDF


# 水印区域配置（相对于页面右下角的偏移量）
WATERMARK_WIDTH = 130   # 水印宽度（像素）
WATERMARK_HEIGHT = 35   # 水印高度（像素）
MARGIN_RIGHT = 10       # 距右边距离
MARGIN_BOTTOM = 10      # 距底部距离
SAMPLE_HEIGHT = 5       # 采样区域高度（水印上方）


def get_background_color(page, x, y, width=1, height=5):
    """
    获取指定位置的背景颜色
    通过渲染小区域并采样像素颜色
    """
    # 创建一个小的裁剪区域
    clip = fitz.Rect(x, y - height, x + width, y)

    # 渲染该区域为图像
    mat = fitz.Matrix(2, 2)  # 2x 缩放以获得更好的采样
    pix = page.get_pixmap(matrix=mat, clip=clip)

    if pix.n < 3:
        return (1, 1, 1)  # 默认白色

    # 获取像素数据并计算平均颜色
    samples = pix.samples
    total_r, total_g, total_b = 0, 0, 0
    pixel_count = 0

    stride = pix.n  # 每个像素的字节数
    for i in range(0, len(samples), stride):
        total_r += samples[i]
        total_g += samples[i + 1]
        total_b += samples[i + 2]
        pixel_count += 1

    if pixel_count == 0:
        return (1, 1, 1)

    # 转换为 0-1 范围
    return (
        total_r / pixel_count / 255,
        total_g / pixel_count / 255,
        total_b / pixel_count / 255
    )


def remove_watermark_from_page(page):
    """
    从单个页面移除水印
    """
    rect = page.rect
    page_width = rect.width
    page_height = rect.height

    # 计算水印区域坐标
    watermark_x = page_width - WATERMARK_WIDTH - MARGIN_RIGHT
    watermark_y = page_height - WATERMARK_HEIGHT - MARGIN_BOTTOM

    # 创建形状对象用于绘制
    shape = page.new_shape()

    # 逐列采样并覆盖（支持渐变背景）
    column_width = 2  # 每次处理的列宽

    for x in range(int(watermark_x), int(watermark_x + WATERMARK_WIDTH), column_width):
        # 从水印上方采样背景颜色
        bg_color = get_background_color(
            page,
            x,
            watermark_y,
            width=column_width,
            height=SAMPLE_HEIGHT
        )

        # 绘制覆盖矩形
        cover_rect = fitz.Rect(
            x,
            watermark_y,
            min(x + column_width, watermark_x + WATERMARK_WIDTH),
            watermark_y + WATERMARK_HEIGHT
        )

        shape.draw_rect(cover_rect)
        shape.finish(color=bg_color, fill=bg_color)

    shape.commit()


def remove_watermark(input_path, output_path=None):
    """
    从 PDF 文件移除水印

    Args:
        input_path: 输入 PDF 文件路径
        output_path: 输出 PDF 文件路径（可选，默认添加 _nowatermark 后缀）
    """
    if output_path is None:
        if input_path.lower().endswith('.pdf'):
            output_path = input_path[:-4] + '_nowatermark.pdf'
        else:
            output_path = input_path + '_nowatermark.pdf'

    print(f"正在处理: {input_path}")

    # 打开 PDF
    doc = fitz.open(input_path)
    total_pages = len(doc)

    print(f"共 {total_pages} 页")

    # 处理每一页
    for page_num in range(total_pages):
        page = doc[page_num]
        remove_watermark_from_page(page)
        print(f"  已处理第 {page_num + 1}/{total_pages} 页")

    # 保存结果
    doc.save(output_path)
    doc.close()

    print(f"完成！已保存到: {output_path}")
    return output_path


def main():
    if len(sys.argv) < 2:
        print("NotebookLM 水印去除工具")
        print("-" * 40)
        print("用法:")
        print(f"  python {sys.argv[0]} <输入PDF> [输出PDF]")
        print()
        print("示例:")
        print(f"  python {sys.argv[0]} my_notebook.pdf")
        print(f"  python {sys.argv[0]} my_notebook.pdf clean_output.pdf")
        print()
        print("如果不指定输出文件名，将自动添加 _nowatermark 后缀")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None

    try:
        remove_watermark(input_path, output_path)
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{input_path}'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
