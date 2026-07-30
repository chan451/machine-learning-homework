import streamlit as st

st.set_page_config(
    page_title="hhhh",
    page_icon="🧊",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'http://www.baidu.com',
        'Report a bug': "https://www.extremelycoolapp.com/bug",
        'About': "# This is a header. This is an *extremely* cool app!"
    }
)
st.title("大标题")
st.header("小标题")
st.subheader("小小标题")
st.write("如何留得住高潮")
st.image(r"C:\Users\chenq\Pictures\2024-09-09 大连站六场FnDs演出顺利完成～002.jpg")
st.audio(r"C:\新建文件夹\Hi-Res\IT'S ABOUT TIME\1.快高长大.m4a")
a=st.text_input("write down your name",type="password")
st.write(a)