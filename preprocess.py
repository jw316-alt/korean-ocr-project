"""이미지 크기 조절 + 전처리 (Grayscale, CLAHE, Adaptive, Otsu)

실행: python preprocess.py [이미지경로] [--width 1800]
"""
import argparse
from pathlib import Path

import cv2
import numpy as np

BASE = Path(__file__).resolve().parent
DEFAULT_INPUT = BASE / "images" / "original.jpg"
RESULTS = BASE / "results"


def load_image(path):
    """한글 경로에서도 읽을 수 있는 이미지 로더"""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"이미지가 없습니다: {path}")
    image = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError(f"이미지를 읽을 수 없습니다: {path}")
    return image


def save_image(path, image):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    ok, buf = cv2.imencode(path.suffix, image)
    if not ok:
        raise ValueError(f"저장 실패: {path}")
    buf.tofile(str(path))


def resize_keep_ratio(image, width=None):
    """가로 길이만 지정하고 비율은 유지. width=None이면 원본 해상도 유지"""
    if width is None:
        return image
    h, w = image.shape[:2]
    if width == w:
        return image
    ratio = width / w
    interpolation = cv2.INTER_AREA if ratio < 1 else cv2.INTER_CUBIC
    return cv2.resize(image, (width, round(h * ratio)), interpolation=interpolation)


def preprocess(image):
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    enhanced = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8)).apply(gray)
    blurred = cv2.GaussianBlur(enhanced, (3, 3), 0)
    adaptive = cv2.adaptiveThreshold(
        blurred, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 41, 7
    )
    _, otsu = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    return {"grayscale": gray, "enhanced": enhanced, "adaptive": adaptive, "otsu": otsu}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--width", type=int, default=None, help="조절할 가로 길이(px)")
    args = parser.parse_args()

    image = load_image(args.input)
    resized = resize_keep_ratio(image, args.width)
    print(f"원본: {image.shape[1]}x{image.shape[0]} -> 사용: {resized.shape[1]}x{resized.shape[0]}")

    for name, result in preprocess(resized).items():
        save_image(RESULTS / f"{name}.jpg", result)
    print(f"저장 완료: {RESULTS}")


if __name__ == "__main__":
    main()
