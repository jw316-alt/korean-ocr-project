import easyocr
import cv2

class KoreanOCR:
    def __init__(self, use_gpu: bool = False):
        self.reader = easyocr.Reader(["ko", "en"], gpu=use_gpu)

    def extract_text(self, image_path: str) -> dict:
        img = cv2.imread(image_path)
        if img is None:
            raise FileNotFoundError(f"이미지를 불러올 수 없습니다: {image_path}")
        raw_results = self.reader.readtext(img)
        items = []
        full_lines = []
        for bbox, text, confidence in raw_results:
            cleaned = text.strip()
            if not cleaned:
                continue
            items.append({"text": cleaned, "confidence": round(float(confidence), 4), "box": [[int(pt[0]), int(pt[1])] for pt in bbox]})
            full_lines.append(cleaned)
        return {"full_text": "\n".join(full_lines), "items": items}

if __name__ == "__main__":
    ocr = KoreanOCR(use_gpu=False)
    try:
        result = ocr.extract_text("sample.jpg")
        print("=== 추출된 전체 텍스트 ===")
        print(result["full_text"])
        print("\n=== 항목별 상세 결과 ===")
        for item in result["items"]:
            print(f"[{item['confidence']:.2f}] {item['text']}")
    except FileNotFoundError as e:
        print(e)
