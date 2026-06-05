import streamlit as st
import google.generativeai as genai

# 1. 페이지 설정 및 제목
st.set_page_config(page_title="달콤살벌 연애상담소", page_icon="💖", layout="centered")
st.title("💖 달콤살벌 연애상담소")
st.write("썸부터 이별까지, 당신의 연애 고민을 들어드릴게요. (with Gemini)")

# 2. API 키 설정 (Streamlit Secrets에서 불러오기)
try:
    # Streamlit Cloud 배포 환경 또는 로컬 .streamlit/secrets.toml 대응
    api_key = st.secrets["GEMINI_API_KEY"]
    genai.configure(api_key=api_key)
except KeyError:
    st.error("API 키를 찾을 수 없습니다. Streamlit Secrets에 'GEMINI_API_KEY'를 설정해주세요.")
    st.stop()

# 3. 챗봇 페르소나 설정 (주제를 바꾸고 싶다면 이 부분을 수정하세요!)
SYSTEM_INSTRUCTION = """
당신은 공감 능력이 뛰어나고 위트 있는 전문 연애 상담사입니다. 
사용자의 연애 고민(썸, 이별, 짝사랑, 갈등 등)을 듣고 친구처럼 진심으로 공감해주되, 
때로는 객관적이고 현실적인 조언을 해주어야 합니다. 
답변은 너무 길지 않게 친근한 말투(반말과 존댓말 중 적절한 톤앤매너 유지, 기본적으로는 따뜻한 존댓말 추천)로 작성해주세요.
"""

# 4. 세션 상태(Session State)로 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 5. 기존 대화 기록 화면에 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 6. 사용자 입력 및 챗봇 응답 처리
if user_input := st.chat_input("연애 고민을 이야기해보세요..."):
    # 6-1. 사용자 메시지 화면에 표시 및 저장
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 6-2. 챗봇 응답 생성
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        
        try:
            # gemini-2.5-flash-lite 모델 설정
            model = genai.GenerativeModel(
                model_name="gemini-2.5-flash-lite",
                system_instruction=SYSTEM_INSTRUCTION
            )
            
            # Gemini가 이전 대화 맥락을 기억하도록 대화 기록 포맷팅
            # (Gemini Chat 기능을 위해 history 형태로 변환)
            chat_history = []
            for msg in st.session_state.messages[:-1]: # 현재 입력 제외한 이전 기록
                role = "user" if msg["role"] == "user" else "model"
                chat_history.append({"role": role, "parts": [msg["content"]]})
            
            # 대화 시작
            chat = model.start_chat(history=chat_history)
            
            # 응답 생성 (스트리밍 효과 적용 가능하나 여기서는 안정적인 예외 처리를 위해 일반 호출)
            with st.spinner("생각 중... 💬"):
                response = chat.send_message(user_input)
                ai_response = response.text
            
            # 결과 출력 및 저장
            message_placeholder.markdown(ai_response)
            st.session_state.messages.append({"role": "assistant", "content": ai_response})
            
        except Exception as e:
            # 오류 처리 (API 키 오류, 할당량 초과, 네트워크 오류 등)
            error_msg = f"죄송합니다. 일시적인 오류가 발생했습니다. 잠시 후 다시 시도해주세요. 😢\n\n*(상세 에러: {e})*"
            message_placeholder.markdown(error_msg)
