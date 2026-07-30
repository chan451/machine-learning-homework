import streamlit as st
import os
from openai import OpenAI
from datetime import datetime
import json

client = OpenAI(
    api_key=os.environ.get('DEEPSEEK_API_KEY'),
    base_url="https://api.deepseek.com")

st.set_page_config(
    page_title="AI assistant",
    page_icon="😍",
    layout="wide",
    initial_sidebar_state="expanded"
)

def save_session():
    if st.session_state.current_session:
        session_data = {
            "name": st.session_state.name,
            "limit_words": st.session_state.limit_words,
            "current_session": st.session_state.current_session,
            "message": st.session_state.messages}
    if not os.path.exists("sessions"):
        os.mkdir("sessions")
    with open(f"sessions/{st.session_state.current_session}.json", "w", encoding="utf-8") as f:
        json.dump(session_data, f, ensure_ascii=False, indent=2)

def generate_time():
    return datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

def load_sessions():
    session_list =[]
    if os.path.exists("sessions"):
        file_list=os.listdir("sessions")
        for file in file_list:
            if file.endswith(".json"):
                session_list.append(file[:-5])
    session_list.sort(reverse=True)
    return session_list

def load_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            with open(f"sessions/{session_name}.json", "r", encoding="utf-8") as f:
                session_data = json.load(f)
                st.session_state.name = session_data["name"]
                st.session_state.limit_words = session_data["limit_words"]
                st.session_state.messages = session_data["message"]
                st.session_state.current_session = session_name
    except Exception:
        st.error("加载会话失败!")

def delete_session(session_name):
    try:
        if os.path.exists(f"sessions/{session_name}.json"):
            os.remove(f"sessions/{session_name}.json")
        if session_name==st.session_state.current_session:
            st.session_state.messages = []
            st.session_state.current_session = generate_time()
    except Exception:
        st.error("删除会话失败!")

if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'name' not in st.session_state:
    st.session_state.name = ''
if 'limit_words' not in st.session_state:
    st.session_state.limit_words = ''
if "current_session" not in st.session_state:
    st.session_state.current_session =generate_time()

st.title("AI assistant")
st.text(f"会话名称：{st.session_state.current_session}")
st.logo("🐢",size="large")
system_prompt ='你是%s，回复限%s字'

for message in st.session_state.messages:
        st.chat_message(message['role']).write(message['content'])

with st.sidebar:
    st.subheader("控制面板")

    if st.button("新建会话",width="stretch",icon="🙌"):
        save_session()
        if st.session_state.messages:
            st.session_state.messages= []
            st.session_state.current_session = generate_time()
            save_session()
            st.rerun ()

    st.text("会话历史")
    session_list = load_sessions()
    for session in session_list:
        col1,col2=st.columns([4,1])
        with col1:
            if st.button(session,width="stretch",type="primary" if session == st.session_state.current_session else "secondary"):
                load_session(session)
                st.rerun()
        with col2:
            if st.button("",key=f"del_{session}",icon="❌"):
                delete_session(session)
                st.rerun()
    st.divider ()
    st.subheader("设置")
    name = st.text_area("身份",placeholder="请输入对方的身份",value="助手")
    limit_words = st.text_input("字数",placeholder="请输入回答的限制字数",value="100")
    if name:
        st.session_state.name = name
    if limit_words:
        st.session_state.limit_words = limit_words

prompt = st.chat_input("请输入你的问题")
if prompt:
    st.chat_message("user").write(prompt)
    print("你输入的是", prompt)

    st.session_state.messages.append({"role": "user", "content": prompt})

    response = client.chat.completions.create(
        model="deepseek-v4-flash",
        messages=[
            {"role": "system", "content": system_prompt%(name,limit_words)},
            *st.session_state.messages
        ],
        stream=True,
        reasoning_effort="high",
        extra_body={"thinking": {"type": "disabled"}}
    )
    # 非流式输出
    # st.chat_message("assistant").write(response.choices[0].message.content)
    # st.session_state.messages.append({"role": "assistant", "content": response.choices[0].message.content})

    # 流式输出
    response_message = st.empty ()
    full_response=""
    for chunk in response:
        full_response += chunk.choices[0].delta.content
        response_message.chat_message("assistant").write(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})
    save_session()

