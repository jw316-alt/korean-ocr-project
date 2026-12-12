
import streamlit as st
import cv2
import numpy as np
import tempfile
import os

from preprocess import preprocess
from recognition import KoreanOCR


st.set_page_config(page_title="한국어 OCR 프로그램")

st.title("한국어 OCR 프로그램")
st.write("이미지를 업로드하면 한국어 텍스트를 추출합니다.")


@st.cache_resource
def load_ocr():
    return KoreanOCR(use_gpu=False)


uploaded_file = st.file_uploader(
    "이미지를 업로드하세요",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file is not None:
    # 업로드 이미지 읽기
    file_bytes = np.frombuffer(uploaded_file.getvalue(), np.uint8)
    image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if image is None:
        st.error("이미지를 읽을 수 없습니다.")
        st.stop()

    st.image(
        cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
        caption="업로드한 원본 이미지",
        use_container_width=True
    )

    # 전처리 방법 선택
    method = st.selectbox(
        "이미지 전처리 방법",
        ["enhanced", "grayscale", "adaptive", "otsu"]
    )

    if st.button("텍스트 인식하기"):
        temp_path = None

        try:
            with st.spinner("이미지 처리 및 OCR 인식 중..."):
                # 이미지 전처리
                processed_images = preprocess(image)
                processed_image = processed_images[method]

                st.image(
                    processed_image,
                    caption=f"전처리 결과: {method}",
                    use_container_width=True
                )

                # 임시 이미지 파일 생성
                with tempfile.NamedTemporaryFile(
                    suffix=".png", delete=False
                ) as temp_file:
                    temp_path = temp_file.name

                cv2.imwrite(temp_path, processed_image)

                # OCR 실행
                ocr = load_ocr()
                result = ocr.extract_text(temp_path)

            st.success("텍스트 인식 완료!")

            st.subheader("인식 결과")
            st.text_area(
                "추출된 텍스트",
                value=result["full_text"],
                height=250
            )

            st.download_button(
                "TXT 파일 다운로드",
                data=result["full_text"],
                file_name="result.txt",
                mime="text/plain"
            )

        except Exception as e:
            st.error(f"오류가 발생했습니다: {e}")

        finally:
            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
