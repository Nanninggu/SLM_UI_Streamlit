import streamlit as st
import requests
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading

# LangGraph API 설정
LANGGRAPH_API_BASE = "http://localhost:8080/api/langgraph"

# 타임아웃 설정 (5분)
TIMEOUT = 300

def check_api_health():
    """API 상태 확인"""
    try:
        response = requests.get(f"{LANGGRAPH_API_BASE}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def get_session_state(session_id):
    """세션 상태 조회"""
    try:
        response = requests.get(f"{LANGGRAPH_API_BASE}/state/{session_id}", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def init_session(session_id, config=None):
    """세션 초기화"""
    try:
        payload = {
            "session_id": session_id,
            "config": config or {"max_messages": 20}
        }
        response = requests.post(f"{LANGGRAPH_API_BASE}/session/init", json=payload, timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def delete_session(session_id):
    """세션 삭제"""
    try:
        response = requests.delete(f"{LANGGRAPH_API_BASE}/session/{session_id}", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def get_available_workflows():
    """사용 가능한 워크플로우 목록 조회"""
    try:
        response = requests.get(f"{LANGGRAPH_API_BASE}/workflows", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def chat_with_langgraph(message, session_id="default", model="exaone3.5:2.4b", temperature=0.7):
    """LangGraph 채팅 API 호출 (기본)"""
    try:
        payload = {
            "message": message,
            "session_id": session_id,
            "model": model,
            "temperature": temperature
        }
        response = requests.post(f"{LANGGRAPH_API_BASE}/chat", json=payload, timeout=TIMEOUT)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def chat_with_langgraph_advanced(message, session_id="default", model="exaone3.5:2.4b",
                                temperature=0.1, top_p=0.9, top_k=20,
                                num_predict=256, repeat_penalty=1.1):
    """LangGraph 고급 채팅 API 호출 (모든 파라미터)"""
    try:
        payload = {
            "message": message,
            "session_id": session_id,
            "model": model,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "num_predict": num_predict,
            "repeat_penalty": repeat_penalty
        }
        response = requests.post(f"{LANGGRAPH_API_BASE}/chat/advanced", json=payload, timeout=TIMEOUT)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def chat_with_langgraph_async(message, session_id="default", model="exaone3.5:2.4b", temperature=0.7):
    """비동기 채팅 API 호출 (기본)"""
    try:
        url = f"{LANGGRAPH_API_BASE}/chat/async"
        payload = {
            "message": message,
            "session_id": session_id,
            "model": model,
            "temperature": temperature
        }

        # 비동기 요청을 위한 스레드 풀 사용
        with ThreadPoolExecutor() as executor:
            future = executor.submit(requests.post, url, json=payload, timeout=TIMEOUT)
            response = future.result(timeout=TIMEOUT)

        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except requests.exceptions.Timeout:
        return False, {"error": "요청 시간이 초과되었습니다. 다시 시도해주세요."}
    except Exception as e:
        return False, {"error": f"API 호출 실패: {str(e)}"}

def chat_with_langgraph_async_advanced(message, session_id="default", model="exaone3.5:2.4b",
                                      temperature=0.1, top_p=0.9, top_k=20,
                                      num_predict=256, repeat_penalty=1.1):
    """비동기 고급 채팅 API 호출 (모든 파라미터)"""
    try:
        url = f"{LANGGRAPH_API_BASE}/chat/async"
        payload = {
            "message": message,
            "session_id": session_id,
            "model": model,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "num_predict": num_predict,
            "repeat_penalty": repeat_penalty
        }

        # 비동기 요청을 위한 스레드 풀 사용
        with ThreadPoolExecutor() as executor:
            future = executor.submit(requests.post, url, json=payload, timeout=TIMEOUT)
            response = future.result(timeout=TIMEOUT)

        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except requests.exceptions.Timeout:
        return False, {"error": "요청 시간이 초과되었습니다. 다시 시도해주세요."}
    except Exception as e:
        return False, {"error": f"API 호출 실패: {str(e)}"}

def chat_with_langgraph_stream(message, session_id="default", model="exaone3.5:2.4b", temperature=0.7):
    """스트리밍 채팅 API 호출"""
    try:
        url = f"{LANGGRAPH_API_BASE}/chat/stream"
        payload = {
            "message": message,
            "session_id": session_id,
            "model": model,
            "temperature": temperature
        }

        response = requests.post(url, json=payload, stream=True, timeout=TIMEOUT)

        if response.status_code == 200:
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        data_str = line_str[6:]  # 'data: ' 제거
                        try:
                            data = json.loads(data_str)
                            yield data
                        except json.JSONDecodeError:
                            continue
        else:
            yield {"success": False, "error": f"HTTP 오류: {response.status_code}"}

    except requests.exceptions.Timeout:
        yield {"success": False, "error": "스트리밍 요청 시간이 초과되었습니다."}
    except Exception as e:
        yield {"success": False, "error": f"스트리밍 API 호출 실패: {str(e)}"}

def execute_workflow(workflow_type, parameters, session_id="default"):
    """워크플로우 실행 (기본)"""
    try:
        payload = {
            "workflow_type": workflow_type,
            "parameters": parameters,
            "session_id": session_id
        }
        response = requests.post(f"{LANGGRAPH_API_BASE}/workflow", json=payload, timeout=TIMEOUT)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def execute_workflow_advanced(workflow_type, parameters, session_id="default",
                             temperature=0.1, top_p=0.9, top_k=20,
                             num_predict=256, repeat_penalty=1.1):
    """고급 워크플로우 실행 (모든 파라미터)"""
    try:
        payload = {
            "workflow_type": workflow_type,
            "parameters": parameters,
            "session_id": session_id,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "num_predict": num_predict,
            "repeat_penalty": repeat_penalty
        }
        response = requests.post(f"{LANGGRAPH_API_BASE}/workflow/advanced", json=payload, timeout=TIMEOUT)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, {"error": str(e)}

def execute_workflow_async(workflow_type, parameters, session_id="default"):
    """비동기 워크플로우 API 호출 (기본)"""
    try:
        url = f"{LANGGRAPH_API_BASE}/workflow/async"
        payload = {
            "workflow_type": workflow_type,
            "parameters": parameters,
            "session_id": session_id
        }

        # 비동기 요청을 위한 스레드 풀 사용
        with ThreadPoolExecutor() as executor:
            future = executor.submit(requests.post, url, json=payload, timeout=TIMEOUT)
            response = future.result(timeout=TIMEOUT)

        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except requests.exceptions.Timeout:
        return False, {"error": "워크플로우 실행 시간이 초과되었습니다. 다시 시도해주세요."}
    except Exception as e:
        return False, {"error": f"워크플로우 실행 실패: {str(e)}"}

def execute_workflow_async_advanced(workflow_type, parameters, session_id="default",
                                   temperature=0.1, top_p=0.9, top_k=20,
                                   num_predict=256, repeat_penalty=1.1):
    """비동기 고급 워크플로우 API 호출 (모든 파라미터)"""
    try:
        url = f"{LANGGRAPH_API_BASE}/workflow/async"
        payload = {
            "workflow_type": workflow_type,
            "parameters": parameters,
            "session_id": session_id,
            "temperature": temperature,
            "top_p": top_p,
            "top_k": top_k,
            "num_predict": num_predict,
            "repeat_penalty": repeat_penalty
        }

        # 비동기 요청을 위한 스레드 풀 사용
        with ThreadPoolExecutor() as executor:
            future = executor.submit(requests.post, url, json=payload, timeout=TIMEOUT)
            response = future.result(timeout=TIMEOUT)

        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except requests.exceptions.Timeout:
        return False, {"error": "워크플로우 실행 시간이 초과되었습니다. 다시 시도해주세요."}
    except Exception as e:
        return False, {"error": f"워크플로우 실행 실패: {str(e)}"}

def show_langgraph_monitor():
    """LangGraph 모니터링 화면 표시"""
    # Gemini 스타일 CSS 추가
    st.markdown("""
    <style>
    /* LangGraph 모니터링 전용 스타일 */
    .langgraph-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 1rem;
        font-family: 'Inter', sans-serif;
    }
    
    .langgraph-section {
        background: rgba(151, 166, 195, 0.15);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 0.1rem;
        margin: 1.5rem 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .langgraph-section:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }
    
    .langgraph-header {
        background: linear-gradient(135deg, rgb(255, 255, 255), rgb(255, 255, 255));
        text-align: center;
        margin-bottom: 2rem;
        padding: 1.5rem 0;
        border-radius: 16px;
        color: white;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.3);
        transition: all 0.3s ease;
    }
    
    .langgraph-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1a73e8;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #4285f4, #1a73e8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .langgraph-subtitle {
        font-size: 1.1rem;
        color: #5f6368;
        font-weight: 400;
    }
    
    .status-card {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.08);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
    }
    
    .status-success {
        border-left: 4px solid #34a853;
        background: rgba(52, 168, 83, 0.05);
    }
    
    .status-error {
        border-left: 4px solid #ea4335;
        background: rgba(234, 67, 53, 0.05);
    }
    
    .status-warning {
        border-left: 4px solid #fbbc04;
        background: rgba(251, 188, 4, 0.05);
    }
    
    .status-info {
        border-left: 4px solid #4285f4;
        background: rgba(66, 133, 244, 0.05);
    }
    </style>
    """, unsafe_allow_html=True)

    # 헤더 섹션
    st.markdown("""
    <div class="langgraph-header">
        <div class="langgraph-title">🔗 LangGraph 모니터링</div>
        <div class="langgraph-subtitle">LangGraph API 상태 및 세션 관리</div>
    </div>
    """, unsafe_allow_html=True)

    # API 상태 확인 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">📊 API 상태</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">LangGraph API의 현재 상태를 확인하고 관리합니다</p>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("🔄 상태 새로고침", key="refresh_status", use_container_width=True):
            st.rerun()

    with col2:
        if st.button("🏥 헬스 체크", key="health_check", use_container_width=True):
            is_healthy, health_data = check_api_health()
            if is_healthy:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ API가 정상 작동 중입니다!")
                st.json(health_data)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ API 연결 실패")
                st.json(health_data)
                st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        if st.button("📋 워크플로우 목록", key="workflows_list", use_container_width=True):
            success, workflows = get_available_workflows()
            if success:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ 워크플로우 목록을 가져왔습니다!")
                st.json(workflows)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ 워크플로우 목록 조회 실패")
                st.json(workflows)
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # 세션 관리 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">👥 세션 관리</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">LangGraph 세션을 생성, 조회, 삭제할 수 있습니다</p>
    """, unsafe_allow_html=True)

    # 세션 ID 입력
    session_id = st.text_input("세션 ID", value="streamlit_monitor", key="session_id_input",
                              placeholder="세션 ID를 입력하세요...")

    col1, col2, col3 = st.columns([1, 1, 1])

    with col1:
        if st.button("🆕 새 세션 시작", key="init_session", use_container_width=True):
            success, result = init_session(session_id)
            if success:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ 새 세션이 시작되었습니다!")
                st.json(result)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ 세션 초기화 실패")
                st.json(result)
                st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        if st.button("📊 세션 상태 조회", key="get_session_state", use_container_width=True):
            success, state = get_session_state(session_id)
            if success:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ 세션 상태를 가져왔습니다!")
                st.json(state)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ 세션 상태 조회 실패")
                st.json(state)
                st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        if st.button("🗑️ 세션 삭제", key="delete_session", use_container_width=True):
            success, result = delete_session(session_id)
            if success:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ 세션이 삭제되었습니다!")
                st.json(result)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ 세션 삭제 실패")
                st.json(result)
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # 채팅 테스트 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">💬 채팅 테스트</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">다양한 방식으로 LangGraph 채팅 API를 테스트할 수 있습니다</p>
    """, unsafe_allow_html=True)

    # 채팅 방식 선택
    chat_mode = st.radio(
        "채팅 방식 선택:",
        ["일반 채팅", "비동기 채팅", "스트리밍 채팅", "고급 채팅", "고급 비동기 채팅"],
        horizontal=True,
        key="chat_mode_select"
    )

    test_message = st.text_area("테스트 메시지", placeholder="LangGraph API를 테스트할 메시지를 입력하세요...", key="test_message",
                               help="💡 테스트할 메시지를 입력하고 아래 버튼을 클릭하세요")

    col1, col2 = st.columns([1, 1])

    with col1:
        model = st.selectbox("모델 선택", ["exaone3.5:2.4b", "gpt-3.5-turbo", "gpt-4"], key="model_select",
                            help="🤖 사용할 AI 모델을 선택하세요")

    with col2:
        temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1, key="temperature_slider",
                               help="🌡️ 응답의 창의성을 조절합니다 (0: 보수적, 2: 창의적)")

    # 고급 파라미터 섹션 (고급 채팅 모드일 때만 표시)
    if chat_mode in ["고급 채팅", "고급 비동기 채팅"]:
        st.markdown("---")
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🎛️ 고급 모델 파라미터</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">모델의 동작을 세밀하게 조정할 수 있습니다</p>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:
            top_p = st.slider("Top-P", 0.0, 1.0, 0.9, 0.05, key="top_p_slider",
                             help="🎯 토큰 선택의 다양성 (높을수록 다양)")
            top_k = st.slider("Top-K", 1, 100, 20, 1, key="top_k_slider",
                             help="🔢 고려할 토큰 수 (높을수록 다양)")

        with col2:
            num_predict = st.slider("Max Tokens", 50, 2048, 256, 50, key="num_predict_slider",
                                   help="📏 최대 생성 토큰 수")
            repeat_penalty = st.slider("Repeat Penalty", 0.0, 2.0, 1.1, 0.1, key="repeat_penalty_slider",
                                      help="🔄 반복 방지 강도 (높을수록 반복 방지)")

        with col3:
            st.markdown("""
            <div class="status-card status-info">
                <h5 style="color: #1a73e8; margin-bottom: 0.5rem;">💡 파라미터 가이드</h5>
                <ul style="font-size: 0.8rem; line-height: 1.4; margin: 0;">
                    <li><strong>Temperature:</strong> 창의성 조절</li>
                    <li><strong>Top-P:</strong> 토큰 다양성</li>
                    <li><strong>Top-K:</strong> 고려 토큰 수</li>
                    <li><strong>Max Tokens:</strong> 최대 길이</li>
                    <li><strong>Repeat Penalty:</strong> 반복 방지</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

    if st.button("🚀 채팅 테스트 실행", key="chat_test", use_container_width=True):
        if test_message.strip():
            if chat_mode == "일반 채팅":
                with st.spinner("LangGraph API 호출 중..."):
                    success, result = chat_with_langgraph(
                        test_message,
                        session_id,
                        model,
                        temperature
                    )

                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ 채팅 테스트 성공!")
                        st.write("**응답:**")
                        st.write(result.get("response", ""))
                        if result.get("context_used"):
                            st.info(f"📚 컨텍스트: {result['context_used']}")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ 채팅 테스트 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)

            elif chat_mode == "비동기 채팅":
                with st.spinner("LangGraph API 호출 중 (비동기 처리)..."):
                    success, result = chat_with_langgraph_async(
                        test_message,
                        session_id,
                        model,
                        temperature
                    )

                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ 비동기 채팅 테스트 성공!")
                        st.write("**응답:**")
                        st.write(result.get("response", ""))
                        if result.get("context_used"):
                            st.info(f"📚 컨텍스트: {result['context_used']}")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ 비동기 채팅 테스트 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)

            elif chat_mode == "고급 채팅":
                with st.spinner("LangGraph 고급 API 호출 중..."):
                    success, result = chat_with_langgraph_advanced(
                        test_message,
                        session_id,
                        model,
                        temperature,
                        top_p,
                        top_k,
                        num_predict,
                        repeat_penalty
                    )

                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ 고급 채팅 테스트 성공!")
                        st.write("**응답:**")
                        st.write(result.get("response", ""))
                        if result.get("context_used"):
                            st.info(f"📚 컨텍스트: {result['context_used']}")
                        if result.get("model_parameters"):
                            st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ 고급 채팅 테스트 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)

            elif chat_mode == "고급 비동기 채팅":
                with st.spinner("LangGraph 고급 API 호출 중 (비동기 처리)..."):
                    success, result = chat_with_langgraph_async_advanced(
                        test_message,
                        session_id,
                        model,
                        temperature,
                        top_p,
                        top_k,
                        num_predict,
                        repeat_penalty
                    )

                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ 고급 비동기 채팅 테스트 성공!")
                        st.write("**응답:**")
                        st.write(result.get("response", ""))
                        if result.get("context_used"):
                            st.info(f"📚 컨텍스트: {result['context_used']}")
                        if result.get("model_parameters"):
                            st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ 고급 비동기 채팅 테스트 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)

            elif chat_mode == "스트리밍 채팅":
                st.markdown('<div class="status-card status-info">', unsafe_allow_html=True)
                st.info("스트리밍 채팅을 시작합니다...")
                st.markdown('</div>', unsafe_allow_html=True)

                # 스트리밍 응답을 위한 컨테이너
                response_container = st.empty()
                status_container = st.empty()

                try:
                    for data in chat_with_langgraph_stream(
                        test_message,
                        session_id,
                        model,
                        temperature
                    ):
                        if data.get("status") == "processing":
                            status_container.markdown(f'<div class="status-card status-info">🔄 {data.get("message", "처리 중...")}</div>', unsafe_allow_html=True)
                        elif data.get("success"):
                            status_container.markdown('<div class="status-card status-success">✅ 완료!</div>', unsafe_allow_html=True)
                            response_container.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            response_container.write("**응답:**")
                            response_container.write(data["response"])
                            if data.get("context_used"):
                                st.info(f"📚 컨텍스트: {data['context_used']}")
                            response_container.markdown('</div>', unsafe_allow_html=True)
                        elif data.get("error"):
                            status_container.markdown('<div class="status-card status-error">❌ 오류 발생</div>', unsafe_allow_html=True)
                            response_container.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            response_container.error(f"오류: {data['error']}")
                            response_container.markdown('</div>', unsafe_allow_html=True)
                            break
                except Exception as e:
                    st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                    st.error(f"스트리밍 처리 중 오류: {str(e)}")
                    st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
            st.warning("⚠️ 테스트 메시지를 입력해주세요.")
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # 워크플로우 테스트 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🔄 워크플로우 테스트</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">다양한 AI 워크플로우를 테스트하고 실행할 수 있습니다</p>
    """, unsafe_allow_html=True)

    workflow_type = st.selectbox(
        "워크플로우 유형",
        ["research", "analysis", "summary", "qa"],
        key="workflow_type_select",
        help="🔧 실행할 워크플로우 유형을 선택하세요"
    )

    # 워크플로우 실행 방식 선택
    workflow_mode = st.radio(
        "실행 방식 선택:",
        ["일반 실행", "비동기 실행", "고급 실행", "고급 비동기 실행"],
        horizontal=True,
        key="workflow_mode_select"
    )

    # 고급 파라미터 섹션 (고급 실행 모드일 때만 표시)
    if workflow_mode in ["고급 실행", "고급 비동기 실행"]:
        st.markdown("---")
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🎛️ 고급 모델 파라미터</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">워크플로우 실행 시 모델의 동작을 세밀하게 조정할 수 있습니다</p>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:
            workflow_temperature = st.slider("Temperature", 0.0, 2.0, 0.1, 0.1, key="workflow_temperature_slider",
                                           help="🌡️ 응답의 창의성을 조절합니다")
            workflow_top_p = st.slider("Top-P", 0.0, 1.0, 0.9, 0.05, key="workflow_top_p_slider",
                                     help="🎯 토큰 선택의 다양성")

        with col2:
            workflow_top_k = st.slider("Top-K", 1, 100, 20, 1, key="workflow_top_k_slider",
                                     help="🔢 고려할 토큰 수")
            workflow_num_predict = st.slider("Max Tokens", 50, 2048, 256, 50, key="workflow_num_predict_slider",
                                           help="📏 최대 생성 토큰 수")

        with col3:
            workflow_repeat_penalty = st.slider("Repeat Penalty", 0.0, 2.0, 1.1, 0.1, key="workflow_repeat_penalty_slider",
                                              help="🔄 반복 방지 강도")
            st.markdown("""
            <div class="status-card status-info">
                <h5 style="color: #1a73e8; margin-bottom: 0.5rem;">💡 워크플로우 가이드</h5>
                <ul style="font-size: 0.8rem; line-height: 1.4; margin: 0;">
                    <li><strong>Research:</strong> 낮은 Temperature 권장</li>
                    <li><strong>Analysis:</strong> 중간 Temperature</li>
                    <li><strong>Summary:</strong> 낮은 Temperature</li>
                    <li><strong>Q&A:</strong> 낮은 Temperature</li>
                </ul>
            </div>
            """, unsafe_allow_html=True)

    if workflow_type == "research":
        topic = st.text_input("연구 주제", placeholder="연구할 주제를 입력하세요...", key="research_topic",
                             help="🔬 연구하고 싶은 주제를 입력하세요")
        if st.button("🔬 연구 실행", key="research_test", use_container_width=True):
            if topic.strip():
                if workflow_mode == "일반 실행":
                    with st.spinner("연구 워크플로우 실행 중..."):
                        success, result = execute_workflow(
                            "research",
                            {"topic": topic},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 연구 완료!")
                            st.write("**연구 결과:**")
                            st.write(result.get("result", {}).get("research_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 연구 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                elif workflow_mode == "비동기 실행":
                    with st.spinner("연구 워크플로우 실행 중 (비동기 처리)..."):
                        success, result = execute_workflow_async(
                            "research",
                            {"topic": topic},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 연구 완료!")
                            st.write("**연구 결과:**")
                            st.write(result.get("result", {}).get("research_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 연구 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif workflow_mode == "고급 실행":
                    with st.spinner("연구 워크플로우 실행 중 (고급 파라미터)..."):
                        success, result = execute_workflow_advanced(
                            "research",
                            {"topic": topic},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 연구 완료!")
                            st.write("**연구 결과:**")
                            st.write(result.get("result", {}).get("research_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 연구 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                else:  # 고급 비동기 실행
                    with st.spinner("연구 워크플로우 실행 중 (고급 비동기 처리)..."):
                        success, result = execute_workflow_async_advanced(
                            "research",
                            {"topic": topic},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 연구 완료!")
                            st.write("**연구 결과:**")
                            st.write(result.get("result", {}).get("research_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 연구 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 연구 주제를 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    elif workflow_type == "analysis":
        data = st.text_area("분석할 데이터", placeholder="분석할 데이터를 입력하세요...", key="analysis_data",
                           help="📊 분석하고 싶은 데이터를 입력하세요")
        analysis_type = st.selectbox("분석 유형", ["trend", "sentiment", "statistical", "general"], key="analysis_type_select",
                                    help="🔍 분석 방식을 선택하세요")
        if st.button("📈 분석 실행", key="analysis_test", use_container_width=True):
            if data.strip():
                if workflow_mode == "일반 실행":
                    with st.spinner("분석 워크플로우 실행 중..."):
                        success, result = execute_workflow(
                            "analysis",
                            {"data": data, "analysis_type": analysis_type},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 분석 완료!")
                            st.write("**분석 결과:**")
                            st.write(result.get("result", {}).get("analysis_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 분석 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                elif workflow_mode == "비동기 실행":
                    with st.spinner("분석 워크플로우 실행 중 (비동기 처리)..."):
                        success, result = execute_workflow_async(
                            "analysis",
                            {"data": data, "analysis_type": analysis_type},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 분석 완료!")
                            st.write("**분석 결과:**")
                            st.write(result.get("result", {}).get("analysis_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 분석 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif workflow_mode == "고급 실행":
                    with st.spinner("분석 워크플로우 실행 중 (고급 파라미터)..."):
                        success, result = execute_workflow_advanced(
                            "analysis",
                            {"data": data, "analysis_type": analysis_type},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 분석 완료!")
                            st.write("**분석 결과:**")
                            st.write(result.get("result", {}).get("analysis_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 분석 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                else:  # 고급 비동기 실행
                    with st.spinner("분석 워크플로우 실행 중 (고급 비동기 처리)..."):
                        success, result = execute_workflow_async_advanced(
                            "analysis",
                            {"data": data, "analysis_type": analysis_type},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 분석 완료!")
                            st.write("**분석 결과:**")
                            st.write(result.get("result", {}).get("analysis_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 분석 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 분석할 데이터를 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    elif workflow_type == "summary":
        content = st.text_area("요약할 내용", placeholder="요약할 내용을 입력하세요...", key="summary_content",
                              help="📝 요약하고 싶은 내용을 입력하세요")
        summary_type = st.selectbox("요약 유형", ["key_points", "brief", "detailed"], key="summary_type_select",
                                   help="📋 요약 방식을 선택하세요")
        if st.button("📝 요약 실행", key="summary_test", use_container_width=True):
            if content.strip():
                if workflow_mode == "일반 실행":
                    with st.spinner("요약 워크플로우 실행 중..."):
                        success, result = execute_workflow(
                            "summary",
                            {"content": content, "summary_type": summary_type},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 요약 완료!")
                            st.write("**요약 결과:**")
                            st.write(result.get("result", {}).get("summary_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 요약 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                elif workflow_mode == "비동기 실행":
                    with st.spinner("요약 워크플로우 실행 중 (비동기 처리)..."):
                        success, result = execute_workflow_async(
                            "summary",
                            {"content": content, "summary_type": summary_type},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 요약 완료!")
                            st.write("**요약 결과:**")
                            st.write(result.get("result", {}).get("summary_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 요약 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif workflow_mode == "고급 실행":
                    with st.spinner("요약 워크플로우 실행 중 (고급 파라미터)..."):
                        success, result = execute_workflow_advanced(
                            "summary",
                            {"content": content, "summary_type": summary_type},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 요약 완료!")
                            st.write("**요약 결과:**")
                            st.write(result.get("result", {}).get("summary_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 요약 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                else:  # 고급 비동기 실행
                    with st.spinner("요약 워크플로우 실행 중 (고급 비동기 처리)..."):
                        success, result = execute_workflow_async_advanced(
                            "summary",
                            {"content": content, "summary_type": summary_type},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 요약 완료!")
                            st.write("**요약 결과:**")
                            st.write(result.get("result", {}).get("summary_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 요약 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 요약할 내용을 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    elif workflow_type == "qa":
        question = st.text_input("질문", placeholder="질문을 입력하세요...", key="qa_question",
                                help="❓ 답변을 원하는 질문을 입력하세요")
        if st.button("❓ Q&A 실행", key="qa_test", use_container_width=True):
            if question.strip():
                if workflow_mode == "일반 실행":
                    with st.spinner("Q&A 워크플로우 실행 중..."):
                        success, result = execute_workflow(
                            "qa",
                            {"question": question},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Q&A 완료!")
                            st.write("**답변:**")
                            st.write(result.get("result", {}).get("qa_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Q&A 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                elif workflow_mode == "비동기 실행":
                    with st.spinner("Q&A 워크플로우 실행 중 (비동기 처리)..."):
                        success, result = execute_workflow_async(
                            "qa",
                            {"question": question},
                            session_id
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Q&A 완료!")
                            st.write("**답변:**")
                            st.write(result.get("result", {}).get("qa_result", ""))
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Q&A 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif workflow_mode == "고급 실행":
                    with st.spinner("Q&A 워크플로우 실행 중 (고급 파라미터)..."):
                        success, result = execute_workflow_advanced(
                            "qa",
                            {"question": question},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Q&A 완료!")
                            st.write("**답변:**")
                            st.write(result.get("result", {}).get("qa_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Q&A 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                else:  # 고급 비동기 실행
                    with st.spinner("Q&A 워크플로우 실행 중 (고급 비동기 처리)..."):
                        success, result = execute_workflow_async_advanced(
                            "qa",
                            {"question": question},
                            session_id,
                            workflow_temperature,
                            workflow_top_p,
                            workflow_top_k,
                            workflow_num_predict,
                            workflow_repeat_penalty
                        )
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Q&A 완료!")
                            st.write("**답변:**")
                            st.write(result.get("result", {}).get("qa_result", ""))
                            if result.get("model_parameters"):
                                st.info(f"🎛️ 사용된 파라미터: {result['model_parameters']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Q&A 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 질문을 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # API 정보 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">ℹ️ API 정보</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">LangGraph API의 상세 정보와 엔드포인트 목록</p>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="status-card status-info">
        <h4 style="color: #1a73e8; margin-bottom: 1rem;">🔗 API Base URL</h4>
        <code style="background: rgba(66, 133, 244, 0.1); padding: 0.5rem; border-radius: 8px; display: block; margin: 1rem 0;">{LANGGRAPH_API_BASE}</code>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">📋 사용 가능한 엔드포인트</h4>
        <ul style="margin-left: 1rem; line-height: 1.8;">
            <li><code>GET /health</code> - API 상태 확인</li>
            <li><code>GET /workflows</code> - 워크플로우 목록 조회</li>
            <li><code>POST /chat</code> - 일반 채팅 API (Temperature만)</li>
            <li><code>POST /chat/advanced</code> - 고급 채팅 API (모든 파라미터)</li>
            <li><code>POST /chat/async</code> - 비동기 채팅 API</li>
            <li><code>POST /chat/stream</code> - 스트리밍 채팅 API</li>
            <li><code>POST /workflow</code> - 일반 워크플로우 실행</li>
            <li><code>POST /workflow/advanced</code> - 고급 워크플로우 실행</li>
            <li><code>POST /workflow/async</code> - 비동기 워크플로우 실행</li>
            <li><code>POST /session/init</code> - 세션 초기화</li>
            <li><code>GET /state/{{sessionId}}</code> - 세션 상태 조회</li>
            <li><code>DELETE /session/{{sessionId}}</code> - 세션 삭제</li>
        </ul>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">🎛️ 고급 모델 파라미터</h4>
        <ul style="margin-left: 1rem; line-height: 1.8;">
            <li><code>temperature</code> - 창의성 조절 (0.0 ~ 2.0)</li>
            <li><code>top_p</code> - 토큰 선택 다양성 (0.0 ~ 1.0)</li>
            <li><code>top_k</code> - 고려할 토큰 수 (1 ~ 100)</li>
            <li><code>num_predict</code> - 최대 생성 토큰 수 (50 ~ 2048)</li>
            <li><code>repeat_penalty</code> - 반복 방지 강도 (0.0 ~ 2.0)</li>
        </ul>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">⏱️ 타임아웃 설정</h4>
        <p style="margin: 0.5rem 0;"><strong>{TIMEOUT}초 (5분)</strong> - 장시간 처리 작업 지원</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # 실시간 모니터링 섹션
    st.markdown('<div class="langgraph-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">📈 실시간 모니터링</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">API와 세션의 현재 상태를 실시간으로 확인합니다</p>
    """, unsafe_allow_html=True)

    if st.button("🔄 실시간 상태 업데이트", key="realtime_update", use_container_width=True):
        # API 상태 확인
        is_healthy, health_data = check_api_health()

        # 세션 상태 확인
        success, state = get_session_state(session_id)

        # 결과 표시
        col1, col2 = st.columns(2)

        with col1:
            if is_healthy:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ API 정상")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ API 오류")
                st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            if success:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ 세션 정상")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 세션 없음")
                st.markdown('</div>', unsafe_allow_html=True)

        # 상세 정보
        st.markdown('<div class="status-card status-info">', unsafe_allow_html=True)
        st.json({
            "api_health": health_data,
            "session_state": state,
            "timestamp": datetime.now().isoformat()
        })
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

