# 이미지 전처리 및 OCR 비교

## 설치 (Colab)
```
!apt-get install -y tesseract-ocr tesseract-ocr-kor
!pip install -r requirements.txt
```
Windows/macOS는 Tesseract와 한국어 데이터(kor)를 따로 설치해야 합니다.

## 실행
1. `images/original.jpg` 에 원본 사진을 넣습니다.
2. `ground_truth.txt` 를 만들어 사진 속 글자를 읽는 순서대로 직접 입력합니다(UTF-8).
3. 아래 명령을 실행합니다.
```
python preprocess.py
python deskew.py
python ocr_comparison.py
```

## 비교 대상
| 구분 | 입력 |
|---|---|
| A | Original |
| B | CLAHE |
| C | Adaptive Threshold |
| D | Otsu Threshold |
| E | 기울기 보정한 원본 |

CER = (S + D + I) / N, 낮을수록 좋습니다. 공백과 줄바꿈은 제외하고 계산합니다.
삽입 오류가 많으면 CER은 100%를 넘을 수 있습니다.

## 결과

측정 환경: Tesseract 5.3.4, `kor+eng`, `--oem 1 --psm 3`. 정답 글자 수 N = 387 (공백 제외).

| 입력 | S | D | I | CER(%) |
|---|---|---|---|---|
| A_original | 25 | 47 | 49 | 31.27 |
| B_clahe | 54 | 10 | 8 | 18.60 |
| C_adaptive | 97 | 41 | 57 | 50.39 |
| D_otsu | 22 | 1 | 9 | 8.27 |
| E_deskew | 25 | 47 | 49 | 31.27 |

- Otsu Threshold의 CER이 가장 낮았습니다.
- CLAHE도 원본보다 CER이 낮았습니다.
- Adaptive Threshold는 원본보다 CER이 높았습니다.
- 이 사진은 추정 기울기가 0도여서 E(기울기 보정)는 A(원본)와 같습니다. 보정 효과는 이 사진으로 평가할 수 없습니다.
- 사진 1장으로 측정한 결과이므로 다른 사진에도 같다고 볼 수는 없습니다.
