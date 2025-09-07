import streamlit as st
import requests
import json
import time
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor
import threading

# AI Agent API 설정
AI_AGENT_API_BASE = "http://localhost:8080/api/agents"

# 타임아웃 설정 (5분)
TIMEOUT = 300

def check_agent_api_health():
    """AI Agent API 상태 확인"""
    try:
        response = requests.get(f"{AI_AGENT_API_BASE}/health", timeout=5)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def get_agents():
    """생성된 Agent 목록 조회"""
    try:
        response = requests.get(f"{AI_AGENT_API_BASE}", timeout=5)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def get_agent(agent_id):
    """특정 Agent 조회"""
    try:
        response = requests.get(f"{AI_AGENT_API_BASE}/{agent_id}", timeout=5)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def create_agent(agent_data):
    """새로운 Agent 생성"""
    try:
        response = requests.post(f"{AI_AGENT_API_BASE}", json=agent_data, timeout=10)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def update_agent(agent_id, agent_data):
    """Agent 수정"""
    try:
        response = requests.put(f"{AI_AGENT_API_BASE}/{agent_id}", json=agent_data, timeout=10)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def delete_agent(agent_id):
    """Agent 삭제"""
    try:
        response = requests.delete(f"{AI_AGENT_API_BASE}/{agent_id}", timeout=5)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def execute_agent_sync(agent_id, message, session_id="default", execution_mode="sync"):
    """Agent 동기/비동기 실행"""
    try:
        url = f"{AI_AGENT_API_BASE}/{agent_id}/execute"
        if execution_mode == "async":
            url += "/async"
            
        payload = {
            "message": message,
            "session_id": session_id
        }
        
        response = requests.post(url, json=payload, timeout=TIMEOUT)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
            
    except Exception as e:
        return False, {"error": str(e)}

def execute_agent_stream(agent_id, message, session_id="default"):
    """Agent 스트리밍 실행"""
    try:
        url = f"{AI_AGENT_API_BASE}/{agent_id}/execute/stream"
        payload = {
            "message": message,
            "session_id": session_id
        }
        
        response = requests.post(url, json=payload, stream=True, timeout=TIMEOUT)
        if response.status_code == 200:
            for line in response.iter_lines():
                if line:
                    line_str = line.decode('utf-8')
                    if line_str.startswith('data: '):
                        data_str = line_str[6:]
                        try:
                            data = json.loads(data_str)
                            yield data
                        except json.JSONDecodeError:
                            continue
        else:
            yield {"success": False, "error": f"HTTP 오류: {response.status_code}"}
            
    except Exception as e:
        yield {"success": False, "error": f"스트리밍 API 호출 실패: {str(e)}"}

def execute_agent(agent_id, message, session_id="default", execution_mode="sync"):
    """Agent 실행 (통합 함수)"""
    if execution_mode == "stream":
        return execute_agent_stream(agent_id, message, session_id)
    else:
        return execute_agent_sync(agent_id, message, session_id, execution_mode)

def test_agent(agent_id, test_data, test_type="single"):
    """Agent 테스트"""
    try:
        url = f"{AI_AGENT_API_BASE}/test/{agent_id}/{test_type}"
        response = requests.post(url, json=test_data, timeout=TIMEOUT)
        if response.status_code == 200:
            try:
                return True, response.json()
            except (ValueError, json.JSONDecodeError):
                return False, {"error": "Invalid JSON response"}
        else:
            return False, {"error": f"HTTP {response.status_code}: {response.text}"}
    except Exception as e:
        return False, {"error": str(e)}

def show_ai_agent():
    """AI Agent 관리 화면 표시"""
    # AI Agent 전용 CSS 추가
    st.markdown("""
    <style>
    /* AI Agent 전용 스타일 */
    .ai-agent-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 1rem;
        font-family: 'Inter', sans-serif;
    }
    
    .ai-agent-section {
        background: rgba(151, 166, 195, 0.15);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 0.1rem;
        margin: 1.5rem 0;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .ai-agent-section:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
    }
    
    .ai-agent-header {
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
    
    .ai-agent-title {
        font-size: 2rem;
        font-weight: 700;
        color: #1a73e8;
        margin-bottom: 0.5rem;
        background: linear-gradient(135deg, #4285f4, #1a73e8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .ai-agent-subtitle {
        font-size: 1.1rem;
        color: #5f6368;
        font-weight: 400;
    }
    
    .agent-card {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.08);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }
    
    .agent-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
    }
    
    .agent-card-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 1rem;
    }
    
    .agent-name {
        font-size: 1.2rem;
        font-weight: 600;
        color: #1a73e8;
        margin: 0;
    }
    
    .agent-role {
        font-size: 0.9rem;
        color: #5f6368;
        background: rgba(66, 133, 244, 0.1);
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        margin: 0;
    }
    
    .agent-description {
        color: #5f6368;
        font-size: 0.95rem;
        line-height: 1.5;
        margin: 0.5rem 0;
    }
    
    .agent-tags {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        margin-top: 1rem;
    }
    
    .agent-tag {
        background: rgba(26, 115, 232, 0.1);
        color: #1a73e8;
        padding: 0.25rem 0.75rem;
        border-radius: 12px;
        font-size: 0.8rem;
        font-weight: 500;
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
    
    .template-card {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 16px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(0, 0, 0, 0.08);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
        cursor: pointer;
        transition: all 0.3s ease;
    }
    
    .template-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
        border-color: #4285f4;
    }
    
    .template-icon {
        font-size: 2rem;
        margin-bottom: 1rem;
    }
    
    .template-title {
        font-size: 1.1rem;
        font-weight: 600;
        color: #1a73e8;
        margin-bottom: 0.5rem;
    }
    
    .template-description {
        color: #5f6368;
        font-size: 0.9rem;
        line-height: 1.4;
        margin-bottom: 1rem;
    }
    
    .template-features {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    
    .template-feature {
        background: rgba(26, 115, 232, 0.1);
        color: #1a73e8;
        padding: 0.25rem 0.5rem;
        border-radius: 8px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    </style>
    """, unsafe_allow_html=True)

    # 헤더 섹션
    st.markdown("""
    <div class="ai-agent-header">
        <div class="ai-agent-title">🤖 AI Agent 관리</div>
        <div class="ai-agent-subtitle">커스텀 AI Agent 생성, 관리 및 실행</div>
    </div>
    """, unsafe_allow_html=True)

    # API 상태 확인 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">📊 API 상태</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">AI Agent API의 현재 상태를 확인합니다</p>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        if st.button("🔄 상태 새로고침", key="refresh_agent_status", use_container_width=True):
            st.rerun()

    with col2:
        if st.button("🏥 헬스 체크", key="agent_health_check", use_container_width=True):
            is_healthy, health_data = check_agent_api_health()
            if is_healthy:
                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                st.success("✅ AI Agent API가 정상 작동 중입니다!")
                st.json(health_data)
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ AI Agent API 연결 실패")
                st.json(health_data)
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Agent 목록 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🤖 생성된 Agent 목록</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">현재 생성된 모든 AI Agent를 확인하고 관리할 수 있습니다</p>
    """, unsafe_allow_html=True)

    if st.button("📋 Agent 목록 새로고침", key="refresh_agents", use_container_width=True):
        success, agents = get_agents()
        if success:
            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
            st.success("✅ Agent 목록을 가져왔습니다!")
            
            if agents and len(agents) > 0:
                for agent in agents:
                    st.markdown(f"""
                    <div class="agent-card">
                        <div class="agent-card-header">
                            <h4 class="agent-name">{agent.get('name', 'Unknown Agent')}</h4>
                            <span class="agent-role">{agent.get('role', 'Unknown Role')}</span>
                        </div>
                        <p class="agent-description">{agent.get('description', 'No description available')}</p>
                        <div class="agent-tags">
                            {''.join([f'<span class="agent-tag">{tag}</span>' for tag in agent.get('tags', [])])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("📝 아직 생성된 Agent가 없습니다. 아래에서 새 Agent를 생성해보세요!")
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
            st.error("❌ Agent 목록 조회 실패")
            st.json(agents)
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Agent 생성 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">➕ 새 Agent 생성</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">템플릿을 사용하거나 직접 설정하여 새로운 AI Agent를 생성합니다</p>
    """, unsafe_allow_html=True)

    # Agent 생성 방식 선택
    creation_mode = st.radio(
        "생성 방식 선택:",
        ["템플릿 사용", "직접 생성"],
        horizontal=True,
        key="creation_mode_select"
    )

    if creation_mode == "템플릿 사용":
        # Agent 템플릿 선택
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🎨 Agent 템플릿 선택</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">미리 정의된 템플릿을 사용하여 빠르게 Agent를 생성할 수 있습니다</p>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)

        with col1:
            st.markdown("""
            <div class="template-card">
                <div class="template-icon">🔬</div>
                <div class="template-title">연구 어시스턴트</div>
                <div class="template-description">학술 연구 및 조사를 도와주는 전문 Agent</div>
                <div class="template-features">
                    <span class="template-feature">정확성</span>
                    <span class="template-feature">논리적 사고</span>
                    <span class="template-feature">문서 분석</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="template-card">
                <div class="template-icon">📊</div>
                <div class="template-title">데이터 분석가</div>
                <div class="template-description">데이터 분석 및 인사이트 도출 전문 Agent</div>
                <div class="template-features">
                    <span class="template-feature">통계 분석</span>
                    <span class="template-feature">시각화</span>
                    <span class="template-feature">패턴 인식</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="template-card">
                <div class="template-icon">📝</div>
                <div class="template-title">콘텐츠 요약 전문가</div>
                <div class="template-description">텍스트 요약 및 정리 전문 Agent</div>
                <div class="template-features">
                    <span class="template-feature">핵심 추출</span>
                    <span class="template-feature">구조화</span>
                    <span class="template-feature">간결성</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("""
            <div class="template-card">
                <div class="template-icon">❓</div>
                <div class="template-title">질문 답변 전문가</div>
                <div class="template-description">Q&A 서비스 전문 Agent</div>
                <div class="template-features">
                    <span class="template-feature">정확한 답변</span>
                    <span class="template-feature">컨텍스트 이해</span>
                    <span class="template-feature">사용자 친화적</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

        # 템플릿 선택
        selected_template = st.selectbox(
            "템플릿 선택:",
            ["연구 어시스턴트", "데이터 분석가", "콘텐츠 요약 전문가", "질문 답변 전문가"],
            key="template_select"
        )

        # 템플릿별 기본 설정
        template_configs = {
            "연구 어시스턴트": {
                "name": "AI 연구원",
                "role": "연구 어시스턴트",
                "description": "학술 연구를 도와주는 AI 어시스턴트",
                "system_prompt": "당신은 전문적인 연구 어시스턴트입니다. 주어진 주제에 대해 체계적이고 정확한 연구를 수행합니다.",
                "temperature": 0.1,
                "top_p": 0.9,
                "max_tokens": 2000
            },
            "데이터 분석가": {
                "name": "AI 데이터 분석가",
                "role": "데이터 분석가",
                "description": "데이터 분석 및 인사이트 도출을 도와주는 AI 어시스턴트",
                "system_prompt": "당신은 전문적인 데이터 분석가입니다. 주어진 데이터를 분석하고 의미있는 인사이트를 도출합니다.",
                "temperature": 0.3,
                "top_p": 0.9,
                "max_tokens": 1500
            },
            "콘텐츠 요약 전문가": {
                "name": "AI 요약 전문가",
                "role": "콘텐츠 요약 전문가",
                "description": "텍스트 요약 및 정리를 도와주는 AI 어시스턴트",
                "system_prompt": "당신은 전문적인 콘텐츠 요약 전문가입니다. 주어진 텍스트를 핵심 내용만 간결하게 요약합니다.",
                "temperature": 0.2,
                "top_p": 0.9,
                "max_tokens": 1000
            },
            "질문 답변 전문가": {
                "name": "AI Q&A 전문가",
                "role": "질문 답변 전문가",
                "description": "Q&A 서비스를 제공하는 AI 어시스턴트",
                "system_prompt": "당신은 전문적인 질문 답변 전문가입니다. 사용자의 질문에 정확하고 도움이 되는 답변을 제공합니다.",
                "temperature": 0.5,
                "top_p": 0.9,
                "max_tokens": 1200
            }
        }

        selected_config = template_configs[selected_template]

        # Agent 기본 정보 입력
        col1, col2 = st.columns(2)
        with col1:
            agent_name = st.text_input("Agent 이름", value=selected_config["name"], key="template_agent_name")
        with col2:
            agent_role = st.text_input("Agent 역할", value=selected_config["role"], key="template_agent_role")

        agent_description = st.text_area("Agent 설명", value=selected_config["description"], key="template_agent_description")

        # 고급 설정
        with st.expander("🎛️ 고급 설정"):
            col1, col2, col3 = st.columns(3)
            with col1:
                temperature = st.slider("Temperature", 0.0, 2.0, selected_config["temperature"], 0.1, key="template_temperature")
            with col2:
                top_p = st.slider("Top-P", 0.0, 1.0, selected_config["top_p"], 0.05, key="template_top_p")
            with col3:
                max_tokens = st.slider("Max Tokens", 50, 4000, selected_config["max_tokens"], 50, key="template_max_tokens")

        # 시스템 프롬프트
        system_prompt = st.text_area("시스템 프롬프트", value=selected_config["system_prompt"], key="template_system_prompt", height=100)

        # 태그 설정
        tags = st.multiselect("태그", ["research", "analysis", "summary", "qa", "academic", "professional"], key="template_tags")

        # Agent 생성 버튼
        if st.button("🚀 Agent 생성", key="create_template_agent", use_container_width=True):
            if agent_name.strip() and agent_role.strip():
                agent_data = {
                    "name": agent_name,
                    "role": agent_role,
                    "description": agent_description,
                    "system_prompt": system_prompt,
                    "model_config": {
                        "temperature": temperature,
                        "top_p": top_p,
                        "max_tokens": max_tokens
                    },
                    "tags": tags
                }

                with st.spinner("Agent 생성 중..."):
                    success, result = create_agent(agent_data)
                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ Agent가 성공적으로 생성되었습니다!")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ Agent 생성 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ Agent 이름과 역할을 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    else:  # 직접 생성
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🛠️ 직접 Agent 생성</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">모든 설정을 직접 구성하여 Agent를 생성합니다</p>
        """, unsafe_allow_html=True)

        # Agent 기본 정보
        col1, col2 = st.columns(2)
        with col1:
            agent_name = st.text_input("Agent 이름", key="custom_agent_name", placeholder="예: 마케팅 전문가")
        with col2:
            agent_role = st.text_input("Agent 역할", key="custom_agent_role", placeholder="예: 마케팅 전략가")

        agent_description = st.text_area("Agent 설명", key="custom_agent_description", placeholder="Agent의 역할과 기능을 설명하세요...")

        # 시스템 프롬프트
        system_prompt = st.text_area("시스템 프롬프트", key="custom_system_prompt", 
                                   placeholder="Agent의 성격과 행동 방식을 정의하는 프롬프트를 입력하세요...", 
                                   height=120)

        # 모델 설정
        st.markdown("---")
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🎛️ 모델 설정</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">AI 모델의 동작을 세밀하게 조정할 수 있습니다</p>
        """, unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        with col1:
            temperature = st.slider("Temperature", 0.0, 2.0, 0.7, 0.1, key="custom_temperature",
                                  help="창의성 조절 (0: 보수적, 2: 창의적)")
        with col2:
            top_p = st.slider("Top-P", 0.0, 1.0, 0.9, 0.05, key="custom_top_p",
                            help="토큰 선택 다양성")
        with col3:
            max_tokens = st.slider("Max Tokens", 50, 4000, 1000, 50, key="custom_max_tokens",
                                 help="최대 생성 토큰 수")

        # 메모리 설정
        st.markdown("---")
        st.markdown("""
        <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🧠 메모리 설정</h4>
        <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">대화 히스토리 관리 방식을 설정합니다</p>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            max_messages = st.slider("최대 메시지 수", 5, 100, 20, 5, key="custom_max_messages")
        with col2:
            memory_type = st.selectbox("메모리 타입", ["window", "sliding", "fixed"], key="custom_memory_type")

        # 태그 설정
        tags = st.multiselect("태그", ["research", "analysis", "summary", "qa", "academic", "professional", "creative", "technical"], key="custom_tags")

        # Agent 생성 버튼
        if st.button("🚀 Agent 생성", key="create_custom_agent", use_container_width=True):
            if agent_name.strip() and agent_role.strip() and system_prompt.strip():
                agent_data = {
                    "name": agent_name,
                    "role": agent_role,
                    "description": agent_description,
                    "system_prompt": system_prompt,
                    "model_config": {
                        "temperature": temperature,
                        "top_p": top_p,
                        "max_tokens": max_tokens
                    },
                    "memory_config": {
                        "max_messages": max_messages,
                        "memory_type": memory_type
                    },
                    "tags": tags
                }

                with st.spinner("Agent 생성 중..."):
                    success, result = create_agent(agent_data)
                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ Agent가 성공적으로 생성되었습니다!")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ Agent 생성 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                st.warning("⚠️ 필수 항목을 모두 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Agent 실행 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🚀 Agent 실행</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">생성된 Agent를 실행하고 테스트할 수 있습니다</p>
    """, unsafe_allow_html=True)

    # Agent 선택
    success, agents = get_agents()
    if success and agents and len(agents) > 0:
        # 디버깅을 위한 Agent 정보 출력
        st.write("**디버깅: Agent 목록**")
        st.json(agents)
        
        # Agent ID 필드 확인
        for i, agent in enumerate(agents):
            st.write(f"Agent {i}: {agent}")
            # 가능한 ID 필드들 확인
            possible_id_fields = ['id', 'agentId', 'agent_id', 'ID', 'Id']
            for field in possible_id_fields:
                if field in agent:
                    st.write(f"  - {field}: {agent[field]}")
        
        # Agent ID 필드 찾기
        def get_agent_id(agent):
            possible_id_fields = ['id', 'agentId', 'agent_id', 'ID', 'Id']
            for field in possible_id_fields:
                if field in agent and agent[field]:
                    return agent[field]
            return None
        
        agent_options = {}
        for agent in agents:
            agent_id = get_agent_id(agent)
            agent_name = agent.get('name', 'Unknown')
            if agent_id:
                agent_options[f"{agent_name} ({agent_id})"] = agent_id
            else:
                agent_options[f"{agent_name} (ID 없음)"] = None
        
        if agent_options:
            selected_agent_display = st.selectbox("실행할 Agent 선택:", list(agent_options.keys()), key="agent_select")
            selected_agent_id = agent_options[selected_agent_display]
        else:
            selected_agent_id = None

        # 실행 방식 선택
        execution_mode = st.radio(
            "실행 방식 선택:",
            ["동기 실행", "비동기 실행", "스트리밍 실행"],
            horizontal=True,
            key="execution_mode_select"
        )

        # 메시지 입력
        message = st.text_area("메시지 입력", placeholder="Agent에게 보낼 메시지를 입력하세요...", key="agent_message", height=100)

        # 세션 ID 입력
        session_id = st.text_input("세션 ID", value="streamlit_session", key="agent_session_id")

        # 실행 버튼
        if st.button("🚀 Agent 실행", key="execute_agent", use_container_width=True):
            if message.strip():
                if selected_agent_id is None:
                    st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                    st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                    st.markdown('</div>', unsafe_allow_html=True)
                elif execution_mode == "동기 실행":
                    with st.spinner("Agent 실행 중..."):
                        success, result = execute_agent(selected_agent_id, message, session_id, "sync")
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Agent 실행 성공!")
                            st.write("**응답:**")
                            st.write(result.get("response", ""))
                            if result.get("context_used"):
                                st.info(f"📚 컨텍스트: {result['context_used']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Agent 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif execution_mode == "비동기 실행":
                    with st.spinner("Agent 실행 중 (비동기 처리)..."):
                        success, result = execute_agent(selected_agent_id, message, session_id, "async")
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ Agent 실행 성공!")
                            st.write("**응답:**")
                            st.write(result.get("response", ""))
                            if result.get("context_used"):
                                st.info(f"📚 컨텍스트: {result['context_used']}")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ Agent 실행 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)

                elif execution_mode == "스트리밍 실행":
                    st.markdown('<div class="status-card status-info">', unsafe_allow_html=True)
                    st.info("스트리밍 실행을 시작합니다...")
                    st.markdown('</div>', unsafe_allow_html=True)

                    # 스트리밍 응답을 위한 컨테이너
                    response_container = st.empty()
                    status_container = st.empty()

                    try:
                        for data in execute_agent_stream(selected_agent_id, message, session_id):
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
                st.warning("⚠️ 메시지를 입력해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
        st.warning("⚠️ 실행할 Agent가 없습니다. 먼저 Agent를 생성해주세요.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Agent 테스트 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">🧪 Agent 테스트</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">Agent의 성능을 다양한 방식으로 테스트할 수 있습니다</p>
    """, unsafe_allow_html=True)

    if success and agents and len(agents) > 0:
        # 테스트할 Agent 선택
        def get_agent_id(agent):
            possible_id_fields = ['id', 'agentId', 'agent_id', 'ID', 'Id']
            for field in possible_id_fields:
                if field in agent and agent[field]:
                    return agent[field]
            return None
        
        test_agent_options = {}
        for agent in agents:
            agent_id = get_agent_id(agent)
            agent_name = agent.get('name', 'Unknown')
            if agent_id:
                test_agent_options[f"{agent_name} ({agent_id})"] = agent_id
        
        if test_agent_options:
            selected_test_agent_display = st.selectbox("테스트할 Agent 선택:", list(test_agent_options.keys()), key="test_agent_select")
            selected_test_agent_id = test_agent_options[selected_test_agent_display]
        else:
            selected_test_agent_id = None

        # 테스트 유형 선택
        test_type = st.radio(
            "테스트 유형 선택:",
            ["단일 테스트", "배치 테스트", "성능 벤치마크"],
            horizontal=True,
            key="test_type_select"
        )

        if test_type == "단일 테스트":
            test_message = st.text_area("테스트 메시지", placeholder="테스트할 메시지를 입력하세요...", key="single_test_message", height=80)
            
            if st.button("🧪 단일 테스트 실행", key="single_test", use_container_width=True):
                if test_message.strip():
                    if selected_test_agent_id is None:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        with st.spinner("단일 테스트 실행 중..."):
                            test_data = {
                                "test_cases": [{
                                    "id": 1,
                                    "message": test_message,
                                    "expected_response": None
                                }],
                                "test_type": "single"
                            }
                            # 디버깅을 위한 데이터 출력
                            st.write("**전송되는 테스트 데이터:**")
                            st.json(test_data)
                            success, result = test_agent(selected_test_agent_id, test_data, "single")
                        if success:
                            st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                            st.success("✅ 단일 테스트 완료!")
                            st.write("**테스트 결과:**")
                            
                            # 응답이 리스트인지 딕셔너리인지 확인
                            if isinstance(result, list):
                                # 리스트 형태의 응답 처리
                                st.write(f"**응답:** {result[0] if result else '응답 없음'}")
                            elif isinstance(result, dict):
                                # 딕셔너리 형태의 응답 처리
                                st.write(result.get("response", ""))
                                if result.get("metrics"):
                                    st.info(f"📊 성능 지표: {result['metrics']}")
                            else:
                                # 기타 형태의 응답 처리
                                st.write(f"**응답:** {result}")
                            
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                            st.error("❌ 단일 테스트 실패")
                            st.json(result)
                            st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                    st.warning("⚠️ 테스트 메시지를 입력해주세요.")
                    st.markdown('</div>', unsafe_allow_html=True)

        elif test_type == "배치 테스트":
            st.markdown("""
            <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">📋 배치 테스트 설정</h4>
            <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">여러 테스트 케이스를 한 번에 실행합니다</p>
            """, unsafe_allow_html=True)

            # 테스트 케이스 입력
            test_cases = st.text_area("테스트 케이스 (한 줄에 하나씩)", placeholder="테스트 메시지 1\n테스트 메시지 2\n테스트 메시지 3", key="batch_test_cases", height=120)
            
            if st.button("🧪 배치 테스트 실행", key="batch_test", use_container_width=True):
                if test_cases.strip():
                    if selected_test_agent_id is None:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        test_messages = [msg.strip() for msg in test_cases.split('\n') if msg.strip()]
                        if test_messages:
                            with st.spinner("배치 테스트 실행 중..."):
                                # 백엔드가 기대하는 데이터 구조로 변경 (각 테스트 케이스를 객체로)
                                test_cases_objects = []
                                for i, message in enumerate(test_messages):
                                    test_cases_objects.append({
                                        "id": i + 1,
                                        "message": message,
                                        "expected_response": None
                                    })
                                
                                test_data = {
                                    "test_cases": test_cases_objects,
                                    "test_type": "batch"
                                }
                                # 디버깅을 위한 데이터 출력
                                st.write("**전송되는 테스트 데이터:**")
                                st.json(test_data)
                                success, result = test_agent(selected_test_agent_id, test_data, "batch")
                            if success:
                                st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                                st.success("✅ 배치 테스트 완료!")
                                st.write("**테스트 결과:**")
                                
                                # 응답이 리스트인지 딕셔너리인지 확인
                                if isinstance(result, list):
                                    # 리스트 형태의 응답 처리
                                    for i, response in enumerate(result, 1):
                                        st.write(f"**테스트 {i}:** {response}")
                                elif isinstance(result, dict):
                                    # 딕셔너리 형태의 응답 처리
                                    responses = result.get("responses", [])
                                    for i, response in enumerate(responses, 1):
                                        st.write(f"**테스트 {i}:** {response}")
                                    if result.get("metrics"):
                                        st.info(f"📊 전체 성능 지표: {result['metrics']}")
                                else:
                                    # 기타 형태의 응답 처리
                                    st.write(f"**응답:** {result}")
                                
                                st.json(result)
                                st.markdown('</div>', unsafe_allow_html=True)
                            else:
                                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                                st.error("❌ 배치 테스트 실패")
                                st.json(result)
                                st.markdown('</div>', unsafe_allow_html=True)
                        else:
                            st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                            st.warning("⚠️ 유효한 테스트 케이스를 입력해주세요.")
                            st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
                    st.warning("⚠️ 테스트 케이스를 입력해주세요.")
                    st.markdown('</div>', unsafe_allow_html=True)

        elif test_type == "성능 벤치마크":
            st.markdown("""
            <h4 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">📊 성능 벤치마크 설정</h4>
            <p style="color: #5f6368; margin-bottom: 1rem; font-size: 0.9rem;">Agent의 성능을 종합적으로 측정합니다</p>
            """, unsafe_allow_html=True)

            col1, col2 = st.columns(2)
            with col1:
                benchmark_iterations = st.slider("테스트 반복 횟수", 1, 10, 3, key="benchmark_iterations")
            with col2:
                benchmark_message = st.text_input("벤치마크 메시지", value="안녕하세요, 테스트입니다.", key="benchmark_message")

            if st.button("🧪 성능 벤치마크 실행", key="benchmark_test", use_container_width=True):
                if selected_test_agent_id is None:
                    st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                    st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    with st.spinner("성능 벤치마크 실행 중..."):
                        # 벤치마크용 테스트 케이스 객체 생성
                        benchmark_cases = []
                        for i in range(benchmark_iterations):
                            benchmark_cases.append({
                                "id": i + 1,
                                "message": benchmark_message,
                                "expected_response": None
                            })
                        
                        test_data = {
                            "test_cases": benchmark_cases,
                            "test_type": "benchmark",
                            "iterations": benchmark_iterations
                        }
                        # 디버깅을 위한 데이터 출력
                        st.write("**전송되는 벤치마크 데이터:**")
                        st.json(test_data)
                        success, result = test_agent(selected_test_agent_id, test_data, "benchmark")
                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ 성능 벤치마크 완료!")
                        st.write("**벤치마크 결과:**")
                        
                        # 응답이 리스트인지 딕셔너리인지 확인
                        if isinstance(result, list):
                            # 리스트 형태의 응답 처리
                            st.write(f"**총 {len(result)}개 실행 완료**")
                            for i, response in enumerate(result, 1):
                                st.write(f"**실행 {i}:** {response}")
                        elif isinstance(result, dict):
                            # 딕셔너리 형태의 응답 처리
                            metrics = result.get("metrics", {})
                            if metrics:
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("평균 응답 시간", f"{metrics.get('avg_response_time', 0):.2f}초")
                                with col2:
                                    st.metric("성공률", f"{metrics.get('success_rate', 0):.1f}%")
                                with col3:
                                    st.metric("토큰 사용량", f"{metrics.get('avg_tokens', 0):.0f}")
                        else:
                            # 기타 형태의 응답 처리
                            st.write(f"**응답:** {result}")
                        
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ 성능 벤치마크 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
        st.warning("⚠️ 테스트할 Agent가 없습니다. 먼저 Agent를 생성해주세요.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # Agent 관리 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">⚙️ Agent 관리</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">생성된 Agent를 수정하거나 삭제할 수 있습니다</p>
    """, unsafe_allow_html=True)

    if success and agents and len(agents) > 0:
        # 관리할 Agent 선택
        def get_agent_id(agent):
            possible_id_fields = ['id', 'agentId', 'agent_id', 'ID', 'Id']
            for field in possible_id_fields:
                if field in agent and agent[field]:
                    return agent[field]
            return None
        
        manage_agent_options = {}
        for agent in agents:
            agent_id = get_agent_id(agent)
            agent_name = agent.get('name', 'Unknown')
            if agent_id:
                manage_agent_options[f"{agent_name} ({agent_id})"] = agent_id
        
        if manage_agent_options:
            selected_manage_agent_display = st.selectbox("관리할 Agent 선택:", list(manage_agent_options.keys()), key="manage_agent_select")
            selected_manage_agent_id = manage_agent_options[selected_manage_agent_display]
        else:
            selected_manage_agent_id = None

        # Agent 정보 조회
        if st.button("📋 Agent 정보 조회", key="get_agent_info", use_container_width=True):
            if selected_manage_agent_id is None:
                st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                with st.spinner("Agent 정보 조회 중..."):
                    success, agent_info = get_agent(selected_manage_agent_id)
                if success:
                    st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                    st.success("✅ Agent 정보를 가져왔습니다!")
                    st.json(agent_info)
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                    st.error("❌ Agent 정보 조회 실패")
                    st.json(agent_info)
                    st.markdown('</div>', unsafe_allow_html=True)

        # Agent 삭제
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🗑️ Agent 삭제", key="delete_agent", use_container_width=True):
                if selected_manage_agent_id is None:
                    st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                    st.error("❌ Agent ID를 찾을 수 없습니다. Agent를 다시 선택해주세요.")
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    with st.spinner("Agent 삭제 중..."):
                        success, result = delete_agent(selected_manage_agent_id)
                    if success:
                        st.markdown('<div class="status-card status-success">', unsafe_allow_html=True)
                        st.success("✅ Agent가 삭제되었습니다!")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                        st.rerun()
                    else:
                        st.markdown('<div class="status-card status-error">', unsafe_allow_html=True)
                        st.error("❌ Agent 삭제 실패")
                        st.json(result)
                        st.markdown('</div>', unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="status-card status-info">
                <h5 style="color: #1a73e8; margin-bottom: 0.5rem;">⚠️ 주의사항</h5>
                <p style="font-size: 0.9rem; margin: 0;">Agent 삭제는 되돌릴 수 없습니다. 신중하게 결정해주세요.</p>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="status-card status-warning">', unsafe_allow_html=True)
        st.warning("⚠️ 관리할 Agent가 없습니다. 먼저 Agent를 생성해주세요.")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)

    # API 정보 섹션
    st.markdown('<div class="ai-agent-section">', unsafe_allow_html=True)
    st.markdown("""
    <h3 style="color: #1a73e8; margin-bottom: 1rem; font-weight: 600;">ℹ️ API 정보</h3>
    <p style="color: #5f6368; margin-bottom: 1.5rem; font-size: 1rem;">AI Agent API의 상세 정보와 엔드포인트 목록</p>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="status-card status-info">
        <h4 style="color: #1a73e8; margin-bottom: 1rem;">🔗 API Base URL</h4>
        <code style="background: rgba(66, 133, 244, 0.1); padding: 0.5rem; border-radius: 8px; display: block; margin: 1rem 0;">{AI_AGENT_API_BASE}</code>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">📋 사용 가능한 엔드포인트</h4>
        <ul style="margin-left: 1rem; line-height: 1.8;">
            <li><code>GET /health</code> - API 상태 확인</li>
            <li><code>GET /</code> - Agent 목록 조회</li>
            <li><code>GET /{{agentId}}</code> - 특정 Agent 조회</li>
            <li><code>POST /</code> - 새 Agent 생성</li>
            <li><code>PUT /{{agentId}}</code> - Agent 수정</li>
            <li><code>DELETE /{{agentId}}</code> - Agent 삭제</li>
            <li><code>POST /{{agentId}}/execute</code> - Agent 동기 실행</li>
            <li><code>POST /{{agentId}}/execute/async</code> - Agent 비동기 실행</li>
            <li><code>POST /{{agentId}}/execute/stream</code> - Agent 스트리밍 실행</li>
            <li><code>POST /test/{{agentId}}/single</code> - 단일 테스트</li>
            <li><code>POST /test/{{agentId}}/batch</code> - 배치 테스트</li>
            <li><code>POST /test/{{agentId}}/benchmark</code> - 성능 벤치마크</li>
        </ul>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">🎛️ Agent 설정 옵션</h4>
        <ul style="margin-left: 1rem; line-height: 1.8;">
            <li><code>name</code> - Agent 이름</li>
            <li><code>role</code> - Agent 역할</li>
            <li><code>description</code> - Agent 설명</li>
            <li><code>system_prompt</code> - 시스템 프롬프트</li>
            <li><code>model_config</code> - 모델 설정 (temperature, top_p, max_tokens)</li>
            <li><code>memory_config</code> - 메모리 설정 (max_messages, memory_type)</li>
            <li><code>tags</code> - Agent 태그</li>
        </ul>
        
        <h4 style="color: #1a73e8; margin: 1.5rem 0 1rem 0;">⏱️ 타임아웃 설정</h4>
        <p style="margin: 0.5rem 0;"><strong>{TIMEOUT}초 (5분)</strong> - 장시간 처리 작업 지원</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
