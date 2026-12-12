"""전처리 전후 OCR 인식률(CER) 비교

준비: ground_truth.txt 에 이미지 속 글자를 사람이 직접 입력
실행: python ocr_comparison.py [이미지경로] [--lang kor+eng] [--width 1800]
"""
import argparse
import csv
import unicodedata

import cv2
import pytesseract

from deskew import correct_skew
from preprocess import (BASE, DEFAULT_INPUT, RESULTS, load_image, preprocess,
                        resize_keep_ratio, save_image)


def normalize(text):
    """한글 자모 통일(NFC) 후 공백/줄바꿈 제거"""
    return "".join(unicodedata.normalize("NFC", text).split())


def edit_counts(reference, hypothesis):
    """편집 거리 계산 -> (치환 S, 삭제 D, 삽입 I)"""
    # 각 칸: (총 오류 수, S, D, I)
    prev = [(j, 0, 0, j) for j in range(len(hypothesis) + 1)]
    for i, r in enumerate(reference, 1):
        cur = [(i, 0, i, 0)]
        for j, h in enumerate(hypothesis, 1):
            t, s, d, ins = prev[j - 1]
            diagonal = (t, s, d, ins) if r == h else (t + 1, s + 1, d, ins)
            t, s, d, ins = prev[j]
            delete = (t + 1, s, d + 1, ins)
            t, s, d, ins = cur[j - 1]
            insert = (t + 1, s, d, ins + 1)
            cur.append(min(diagonal, delete, insert, key=lambda x: x[0]))
        prev = cur
    return prev[-1][1:]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", nargs="?", default=DEFAULT_INPUT)
    parser.add_argument("--truth", default=BASE / "ground_truth.txt")
    parser.add_argument("--lang", default="kor+eng")
    parser.add_argument("--width", type=int, default=None)
    args = parser.parse_args()

    with open(args.truth, encoding="utf-8-sig") as f:
        reference = normalize(f.read())
    if not reference:
        raise SystemExit("ground_truth.txt 가 비어 있습니다.")

    image = resize_keep_ratio(load_image(args.input), args.width)
    processed = preprocess(image)
    deskewed, angle = correct_skew(image)

    targets = {
        "A_original": image,
        "B_clahe": processed["enhanced"],
        "C_adaptive": processed["adaptive"],
        "D_otsu": processed["otsu"],
        "E_deskew": deskewed,
    }

    RESULTS.mkdir(exist_ok=True)
    rows = []
    for name, target in targets.items():
        save_image(RESULTS / f"{name}.png", target)
        rgb = cv2.cvtColor(target, cv2.COLOR_BGR2RGB) if target.ndim == 3 else target
        text = pytesseract.image_to_string(rgb, lang=args.lang, config="--oem 1 --psm 3")
        (RESULTS / f"{name}.txt").write_text(text, encoding="utf-8")

        hypothesis = normalize(text)
        s, d, i = edit_counts(reference, hypothesis)
        cer = (s + d + i) / len(reference)
        rows.append([name, len(reference), s, d, i, round(cer * 100, 2)])

    header = ["image", "N", "S", "D", "I", "CER(%)"]
    with open(RESULTS / "ocr_result.csv", "w", newline="", encoding="utf-8-sig") as f:
        csv.writer(f).writerows([header] + rows)

    print(f"추정 기울기: {angle:.2f}도\n")
    print(f"{'image':<12}{'N':>6}{'S':>6}{'D':>6}{'I':>6}{'CER(%)':>9}")
    for row in rows:
        print(f"{row[0]:<12}{row[1]:>6}{row[2]:>6}{row[3]:>6}{row[4]:>6}{row[5]:>9.2f}")
    best = min(rows, key=lambda r: r[5])
    print(f"\nCER이 가장 낮은 입력: {best[0]} ({best[5]}%)")


if __name__ == "__main__":
    main()
