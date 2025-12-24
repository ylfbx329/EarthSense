import logging
from io import BytesIO
from typing import Tuple

import numpy as np
from PIL import Image


def logging_init(level=logging.INFO):
    """
    初始化logging模块。
    设置日志级别，日志消息样式、输出流（控制台）
    :param level: 日志级别，默认为INFO
    """
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler()
        ]
    )


def arr2img(arr: np.ndarray, channel_first: bool = False):
    # 默认2%线性拉伸，用于生成缩略图
    mode = "RGB" if len(arr.shape) == 3 else "L"
    eps = np.finfo(np.float32).eps

    if len(arr.shape) == 3 and channel_first:
        arr = arr.transpose(1, 2, 0)

    min = np.percentile(arr, q=2, axis=(0, 1))
    max = np.percentile(arr, q=98, axis=(0, 1))

    # 对每个通道进行标准化
    img_arr = (arr - min) / np.maximum(max - min, eps) * 255
    img_arr = img_arr.astype(np.uint8)
    img = Image.fromarray(img_arr, mode=mode)
    return img


def img2bytes(img, fmt="PNG"):
    buf = BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()


def ndarray_to_blob(arr: np.ndarray) -> Tuple[bytes, str, str]:
    """
    把 numpy 数组转换为 (blob, shape_str, dtype_str)，
    方便直接塞到 LargeBinary + shape + dtype 三列里。
    """
    blob = arr.tobytes()
    shape_str = ",".join(str(s) for s in arr.shape)
    dtype_str = str(arr.dtype)
    return blob, shape_str, dtype_str


def blob_to_ndarray(blob: bytes, shape_str: str, dtype_str: str) -> np.ndarray:
    """
    把数据库中的 (blob, shape_str, dtype_str) 还原为 numpy 数组。
    """
    shape = tuple(int(s) for s in shape_str.split(","))
    dtype = np.dtype(dtype_str)
    return np.frombuffer(blob, dtype=dtype).reshape(shape)
