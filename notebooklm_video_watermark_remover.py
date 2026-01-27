#!/usr/bin/env python3
"""
NotebookLM Video Watermark Remover
移除 NotebookLM 导出视频右下角的水印

支持两种模式：
1. 裁剪模式（默认）：裁掉水印区域，视频尺寸略微缩小
2. 覆盖模式：用背景色覆盖水印，保持原始尺寸

使用方法：
    python notebooklm_video_watermark_remover.py input.mp4 [output.mp4] [--mode crop|cover]
"""

import sys
import argparse
import numpy as np

try:
    import cv2
except ImportError:
    print("错误: 请先安装 opencv-python")
    print("运行: pip install opencv-python")
    sys.exit(1)


# 水印区域配置（相对于视频右下角）
WATERMARK_WIDTH = 150    # 水印宽度（像素）
WATERMARK_HEIGHT = 40    # 水印高度（像素）
MARGIN_RIGHT = 10        # 距右边距离
MARGIN_BOTTOM = 10       # 距底部距离
SAMPLE_HEIGHT = 10       # 采样区域高度


def get_background_color(frame, x, y, width, height):
    """
    从指定区域采样背景颜色
    """
    sample_region = frame[y:y+height, x:x+width]
    if sample_region.size == 0:
        return [255, 255, 255]  # 默认白色

    # 计算平均颜色
    avg_color = np.mean(sample_region, axis=(0, 1))
    return avg_color.astype(np.uint8)


def remove_watermark_cover(frame):
    """
    覆盖模式：用背景色覆盖水印区域
    """
    h, w = frame.shape[:2]

    # 计算水印区域
    wm_x = w - WATERMARK_WIDTH - MARGIN_RIGHT
    wm_y = h - WATERMARK_HEIGHT - MARGIN_BOTTOM

    # 确保坐标有效
    wm_x = max(0, wm_x)
    wm_y = max(0, wm_y)

    # 逐列采样并覆盖（支持渐变背景）
    col_width = 5  # 每次处理的列宽

    for x in range(wm_x, min(wm_x + WATERMARK_WIDTH, w), col_width):
        # 从水印上方采样背景颜色
        sample_x = x
        sample_y = max(0, wm_y - SAMPLE_HEIGHT)

        bg_color = get_background_color(
            frame,
            sample_x,
            sample_y,
            min(col_width, w - sample_x),
            SAMPLE_HEIGHT
        )

        # 用背景色覆盖
        end_x = min(x + col_width, wm_x + WATERMARK_WIDTH, w)
        end_y = min(wm_y + WATERMARK_HEIGHT, h)
        frame[wm_y:end_y, x:end_x] = bg_color

    return frame


def remove_watermark_crop(frame):
    """
    裁剪模式：裁掉水印区域
    """
    h, w = frame.shape[:2]

    # 计算裁剪区域（去掉底部水印区域）
    crop_height = WATERMARK_HEIGHT + MARGIN_BOTTOM + 5  # 多裁一点确保干净
    crop_width = WATERMARK_WIDTH + MARGIN_RIGHT + 5

    # 只裁剪右下角，保留大部分画面
    # 方案：裁掉底部一小条
    new_h = h - crop_height

    return frame[:new_h, :, :]


def process_video(input_path, output_path, mode='crop'):
    """
    处理视频文件

    Args:
        input_path: 输入视频路径
        output_path: 输出视频路径
        mode: 'crop' 裁剪模式 或 'cover' 覆盖模式
    """
    print(f"正在处理: {input_path}")
    print(f"模式: {'裁剪' if mode == 'crop' else '覆盖'}")

    # 打开视频
    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise Exception(f"无法打开视频文件: {input_path}")

    # 获取视频属性
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    print(f"原始分辨率: {width}x{height}")
    print(f"帧率: {fps}")
    print(f"总帧数: {total_frames}")

    # 计算输出尺寸
    if mode == 'crop':
        crop_height = WATERMARK_HEIGHT + MARGIN_BOTTOM + 5
        out_width = width
        out_height = height - crop_height
    else:
        out_width = width
        out_height = height

    print(f"输出分辨率: {out_width}x{out_height}")

    # 创建视频写入器
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(output_path, fourcc, fps, (out_width, out_height))

    if not out.isOpened():
        cap.release()
        raise Exception(f"无法创建输出文件: {output_path}")

    # 处理每一帧
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # 移除水印
        if mode == 'crop':
            processed = remove_watermark_crop(frame)
        else:
            processed = remove_watermark_cover(frame)

        out.write(processed)

        frame_count += 1
        if frame_count % 100 == 0 or frame_count == total_frames:
            progress = frame_count / total_frames * 100
            print(f"  进度: {frame_count}/{total_frames} ({progress:.1f}%)")

    # 释放资源
    cap.release()
    out.release()

    print(f"完成！已保存到: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description='NotebookLM 视频水印去除工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  python %(prog)s video.mp4                      # 裁剪模式
  python %(prog)s video.mp4 clean.mp4            # 指定输出文件
  python %(prog)s video.mp4 --mode cover         # 覆盖模式
  python %(prog)s video.mp4 -m cover             # 覆盖模式简写

模式说明:
  crop  - 裁剪模式（默认）：裁掉底部水印区域，视频高度略微减少
  cover - 覆盖模式：用背景色覆盖水印，保持原始尺寸
        '''
    )

    parser.add_argument('input', help='输入视频文件')
    parser.add_argument('output', nargs='?', help='输出视频文件（可选）')
    parser.add_argument('-m', '--mode', choices=['crop', 'cover'],
                        default='crop', help='处理模式: crop(裁剪) 或 cover(覆盖)')

    args = parser.parse_args()

    input_path = args.input
    output_path = args.output

    if output_path is None:
        if input_path.lower().endswith('.mp4'):
            output_path = input_path[:-4] + '_nowatermark.mp4'
        else:
            output_path = input_path + '_nowatermark.mp4'

    try:
        process_video(input_path, output_path, args.mode)
    except FileNotFoundError:
        print(f"错误: 找不到文件 '{input_path}'")
        sys.exit(1)
    except Exception as e:
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
