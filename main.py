import streamlit as st

st.title("한국어 OCR 프로그램")

uploaded_file = st.file_uploader(
    "이미지를 업로드하세요",
    type=["jpg", "jpeg", "png"]
)

if uploaded_file:
    st.image(uploaded_file, caption="업로드한 이미지", use_container_width=True)

    result = st.text_area("인식 결과")

    st.download_button(
        "TXT 파일 저장",
        result,
        file_name="result.txt",
        mime="text/plain"
    )