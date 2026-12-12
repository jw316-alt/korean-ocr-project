# 한국어 OCR 프로그램

## 1. 프로젝트 소개

본 프로젝트는 이미지에 포함된 한국어 및 영어 텍스트를 자동으로 추출하는 OCR(Optical Character Recognition) 프로그램입니다.

Streamlit을 이용한 사용자 인터페이스를 제공하며, OpenCV를 활용한 이미지 전처리와 EasyOCR을 이용한 문자 인식 기능을 구현했습니다.

### 주요 기능
- 이미지 업로드 (JPG, JPEG, PNG)
- 이미지 전처리 방법 선택
- 한국어 및 영어 텍스트 자동 인식
- 인식된 텍스트 화면 출력
- 추출된 텍스트를 TXT 파일로 다운로드

## 2. 사용 기술 및 라이브러리

| 기술 | 용도 |
|---|---|
| Python | 프로그램 개발 |
| Streamlit | 사용자 인터페이스 |
| OpenCV | 이미지 처리 및 전처리 |
| NumPy | 이미지 데이터 처리 |
| EasyOCR | 한국어 및 영어 문자 인식 |
| Git / GitHub | 버전 관리 및 협업 |

## 3. 설치 방법

Python이 설치된 환경에서 프로젝트를 내려받습니다.

```bash
git clone https://github.com/jw316-alt/korean-ocr-project.git
cd korean-ocr-project
```

필요한 라이브러리를 설치합니다.

```bash
python -m pip install -r requirements.txt
```

## 4. 실행 방법

다음 명령어로 프로그램을 실행합니다.

```bash
python -m streamlit run main.py
```

실행하면 브라우저에서 프로그램 화면이 열립니다.

## 5. 프로그램 사용 방법

1. 이미지 업로드 버튼을 눌러 JPG, JPEG, PNG 파일을 선택합니다.
2. 원하는 이미지 전처리 방법을 선택합니다.
3. '텍스트 인식하기' 버튼을 누릅니다.
4. 이미지에서 추출된 텍스트를 확인합니다.
5. 'TXT 파일 다운로드' 버튼을 눌러 결과를 저장합니다.

## 6. 프로그램 실행 화면

![한국어 OCR 프로그램 실행 화면](KakaoTalk_20261212_223945615.png)

<img width="826" height="1164" alt="image" src="https://github.com/user-attachments/assets/c61d15f5-07b1-49de-aae5-c463d5d7e5fc" />


## 7. 이미지 전처리 및 OCR 비교 실험

이미지 전처리 방법에 따른 OCR 인식 성능을 비교하기 위해 Tesseract를 이용한 실험을 진행했습니다.

### 비교 대상

| 구분 | 전처리 방법 |
|---|---|
| A | Original |
| B | CLAHE |
| C | Adaptive Threshold |
| D | Otsu Threshold |
| E | 기울기 보정한 원본 |

CER(Character Error Rate)은 문자 인식 오류율을 나타내며, 값이 낮을수록 인식 성능이 좋습니다.

### 실험 결과

측정 환경: Tesseract 5.3.4, `kor+eng`, `--oem 1 --psm 3`

정답 글자 수 N = 387 (공백 제외)

| 입력 | S | D | I | CER(%) |
|---|---:|---:|---:|---:|
| A_original | 25 | 47 | 49 | 31.27 |
| B_clahe | 54 | 10 | 8 | 18.60 |
| C_adaptive | 97 | 41 | 57 | 50.39 |
| D_otsu | 22 | 1 | 9 | 8.27 |
| E_deskew | 25 | 47 | 49 | 31.27 |

### 실험 결과 분석

- Otsu Threshold의 CER이 가장 낮았습니다.
- CLAHE도 원본보다 인식 성능이 향상되었습니다.
- Adaptive Threshold는 원본보다 CER이 높았습니다.
- 실험에 사용한 사진의 추정 기울기가 0도였기 때문에 기울기 보정 결과는 원본과 동일했습니다.
- 단일 이미지 실험 결과이므로 모든 이미지에서 동일한 성능이 나타난다고 볼 수는 없습니다.

※ 위 실험은 Tesseract를 이용한 별도의 전처리 성능 비교이며, 실제 프로그램의 문자 인식에는 EasyOCR을 사용합니다.

## 8. 참고 자료

- [EasyOCR 공식 GitHub](https://github.com/JaidedAI/EasyOCR)
- [OpenCV 공식 문서](https://docs.opencv.org/)
- [Streamlit 공식 문서](https://docs.streamlit.io/)
- [Tesseract OCR 공식 GitHub](https://github.com/tesseract-ocr/tesseract)
