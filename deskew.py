"""글줄 기울기 추정 및 보정

실행: python deskew.py [이미지경로]
"""
import sys

import cv2
import numpy as np

from preprocess import DEFAULT_INPUT, RESULTS, load_image, save_image


def estimate_skew(image, max_angle=20):
    """글줄 단위로 minAreaRect를 적용하고 각도의 중앙값을 반환(도)"""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape

    # 그림자에 강하도록 적응형 이진화 (글자 = 흰색)
    binary = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY_INV, 41, 15
    )
    # 가로로 팽창시켜 글자들을 한 줄로 연결
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (max(15, w // 60), 3))
    lines = cv2.dilate(binary, kernel)

    contours, _ = cv2.findContours(lines, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    angles = []
    for contour in contours:
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        # OpenCV 버전마다 rect의 각도 기준이 달라서, 긴 변의 방향을 직접 계산
        edges = [box[1] - box[0], box[2] - box[1]]
        long_edge = max(edges, key=np.linalg.norm)
        short_edge = min(edges, key=np.linalg.norm)
        length = np.linalg.norm(long_edge)
        if length < w * 0.15 or length < 5 * np.linalg.norm(short_edge):
            continue  # 글줄로 보기 어려운 덩어리는 제외
        angle = np.degrees(np.arctan2(long_edge[1], long_edge[0]))
        angle = (angle + 90) % 180 - 90
        if abs(angle) <= max_angle:
            angles.append(angle)

    if len(angles) < 3:
        return 0.0  # 근거가 부족하면 회전하지 않음
    return float(np.median(angles))


def rotate(image, angle):
    """모서리가 잘리지 않도록 캔버스를 넓혀 회전"""
    h, w = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
    cos, sin = abs(matrix[0, 0]), abs(matrix[0, 1])
    new_w, new_h = int(h * sin + w * cos), int(h * cos + w * sin)
    matrix[0, 2] += (new_w - w) / 2
    matrix[1, 2] += (new_h - h) / 2
    return cv2.warpAffine(
        image, matrix, (new_w, new_h),
        flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE,
    )


def correct_skew(image):
    angle = estimate_skew(image)
    if abs(angle) < 0.1:
        return image, angle
    return rotate(image, angle), angle


def side_by_side(before, after):
    height = max(before.shape[0], after.shape[0])
    pad = lambda img: cv2.copyMakeBorder(
        img, 0, height - img.shape[0], 0, 20, cv2.BORDER_CONSTANT, value=(0, 0, 255)
    )
    return np.hstack([pad(before), pad(after)])


def main():
    image = load_image(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_INPUT)
    corrected, angle = correct_skew(image)
    print(f"추정 기울기: {angle:.2f}도")
    save_image(RESULTS / "deskewed.jpg", corrected)
    save_image(RESULTS / "deskew_compare.jpg", side_by_side(image, corrected))
    print(f"저장 완료: {RESULTS}")


if __name__ == "__main__":
    main()
