import streamlit as st

st.set_page_config(page_title="중등 국어 서논술형 정밀 채점 시스템", layout="wide")

st.title("🎯 국어과 서논술형 1~3세트 통합 자동 채점 시스템")
st.subheader("교과협의회 루브릭 및 정밀 오개념 필터링 적용 버전")
st.markdown("---")

# 세트 선택 셀렉트박스
set_choice = st.sidebar.selectbox("📂 채점할 문항 세트를 선택하세요:", ["1번 세트 (사회적 촉진/억제)", "2번 세트 (정전기의 특징)", "3번 세트 (음식과 삶)"])

# ------------------------------------------------------------------
# 데이터베이스 & 정밀 로직 빌딩
# ------------------------------------------------------------------
rubric_db = {
    "1번 세트 (사회적 촉진/억제)": {
        "m1": {"keywords_g": ["쉬운", "취미", "노력"], "keywords_n": ["혼자", "차분", "집중"], "keywords_d": ["억제"],
               "cross_err_g": "어려운", "cross_err_d": "촉진"},
        "m2": {
            "비교와 대조": {"req": ["쉬운", "어려운", "혼자", "함께"], "forbidden": ["원인", "결과", "때문에"], "concl": ["효율", "다르게"]},
            "예시": {"req": ["과목", "모임", "예", "들면"], "forbidden": ["반대", "다르게", "대조"], "concl": ["방법", "효율"]}
        }
    },
    "2번 세트 (정전기의 특징)": {
        "m1": {"keywords_g": ["고여", "물"], "keywords_n": ["이동", "머물", "정지"], "keywords_d": ["위험하지", "피해 가 없다"],
               "cross_err_g": "흐르는", "cross_err_d": "위험"},
        "m2": {
            "정의": {"req": ["뜻", "개념", "말한다", "정전기란"], "forbidden": ["처럼", "듯이", "비유", "물"], "concl": ["전기 현상", "전기"]},
            "비교와 대조 (유추)": {"req": ["물", "흐르는", "고여"], "forbidden": ["정의", "개념", "의미한다"], "concl": ["다르다", "특징", "비유"]}
        }
    },
    "3번 세트 (음식과 삶)": {
        "m1": {"keywords_g": ["경험", "감정", "다르게", "받아"], "keywords_n": ["사람", "풍경", "아름다움", "음미"], "keywords_d": ["음식", "삼켜", "맛", "느낄"],
               "cross_err_g": "음식", "cross_err_d": ["세상", "풍경"]}, # 오개념 필터
        "m2": {
            "비교와 대조 (유추)": {"req": ["음식", "맛", "삼키", "음미", "살아가는", "삶"], "forbidden": ["결과", "때문에", "초래"], "concl": ["태도", "필요"]},
            "인과": {"req": ["빠르게", "달리", "결과", "못한다", "포착"], "forbidden": ["마치", "처럼", "듯이", "음식"], "concl": ["수 없다", "초래"]}
        }
    }
}

current_data = rubric_db[set_choice]

# ------------------------------------------------------------------
# UI 및 입력창 구현
# ------------------------------------------------------------------
col1, col2 = st.columns([1, 1])

with col1:
    st.header(f"📥 [{set_choice}] 학생 답안 입력")
    
    st.subheader("[문항 1] 표의 빈칸 요약형 채우기")
    ans_g = st.text_input("㉠ 칸 답안 입력:", placeholder="의미 맥락이 통하면 용어 없이도 통과됩니다.")
    ans_n = st.text_input("㉡ 칸 답안 입력:", placeholder="오개념 혼용 시 자동으로 걸러집니다.")
    ans_d = st.text_input("㉢ 칸 답안 입력:", placeholder="정확한 논리 방향을 기재하세요.")
    
    st.markdown("---")
    st.subheader("[문항 2] 설명 방법을 적용한 문장 서술 (㉮)")
    
    method1 = st.selectbox("첫 번째 문장의 설명 방법:", list(current_data["m2"].keys()), key="opt1")
    txt1 = st.text_area("첫 번째 문장 (1) 입력:", height=80)
    
    method2 = st.selectbox("두 번째 문장의 설명 방법:", list(current_data["m2"].keys()), key="opt2")
    txt2 = st.text_area("두 번째 문장 (2) 입력:", height=80)

with col2:
    st.header("📊 실시간 기준 검증 및 피드백")
    
    if st.button("🔍 루브릭 기반 자동 채점 가동", type="primary"):
        
        # 1번 문항 검증 로직
        st.subheader("1️⃣ 문항 1 검증")
        m1_cfg = current_data["m1"]
        score1 = 0
        
        # ㉠ 검증
        if any(k in ans_g for k in m1_cfg["keywords_g"]):
            # 오개념 필터 작동 (타 개념의 금지어가 검출되었을 때)
            if isinstance(m1_cfg["cross_err_g"], list) and any(e in ans_g for e in m1_cfg["cross_err_g"]):
                st.error("㉠ 오답 (오개념 필터): 영역 간 특성을 혼동하여 기술했습니다.")
            elif isinstance(m1_cfg["cross_err_g"], str) and m1_cfg["cross_err_g"] in ans_g and "경험" not in ans_g:
                st.error("㉠ 오답 (오개념 필터): 대조 개념의 키워드가 혼입되었습니다.")
            else:
                st.success("㉠ 통과: 핵심 의미 맥락 일치 (용어 불일치 허용)")
                score1 += 1
        else:
            st.error("㉠ 미달: 필수 의미 표현 부족")
            
        # ㉡ 검증
        if any(k in ans_n for k in m1_cfg["keywords_n"]):
            st.success("㉡ 통과: 올바른 태도/방향성 기술 확인")
            score1 += 1
        else:
            st.error("㉡ 미달: 필수 의미 표현 부족")
            
        # ㉢ 검증
        if any(k in ans_d for k in m1_cfg["keywords_d"]) or ("삼켜" in ans_d):
            if isinstance(m1_cfg["cross_err_d"], list) and any(e in ans_d for e in m1_cfg["cross_err_d"]):
                st.error("㉢ 오답 (오개념 필터): 음식 칸에 세상/삶의 결과를 기술하는 오류를 범했습니다.")
            elif isinstance(m1_cfg["cross_err_d"], str) and m1_cfg["cross_err_d"] in ans_d:
                st.error("㉢ 오답 (오개념 필터): 인과 관계의 방향이 반대로 설정되었습니다.")
            else:
                st.success("㉢ 통과: 조건에 맞는 인과적 결과 도달")
                score1 += 1
        else:
            st.error("㉢ 미달: 필수 의미 표현 부족")
            
        st.metric("문항 1 획득 점수", f"{score1} / 3 점")
        
        # 2번 문항 검증 로직
        st.markdown("---")
        st.subheader("2️⃣ 문항 2 검증")
        score2 = 0
        
        if method1 == method2:
            st.error("⛔ 조건 위반: 반드시 서로 '다른' 2가지의 설명 방법을 지정해야 합니다.")
        else:
            # 문장 1 검사
            st.markdown(f"**🔹 문장 (1) 검증 [{method1}]**")
            cfg1 = current_data["m2"][method1]
            if not any(k in txt1 for k in cfg1["req"]):
                st.error(f"❌ 감점: [{method1}] 방법의 언어적 특성이나 필수 소재가 드러나지 않음 (의미 미달)")
            elif any(k in txt1 for k in cfg1["forbidden"]):
                st.error("❌ 감점: 타 설명 방법의 표현 형식과 혼용되어 오개념의 소지가 있음 (형식 위반)")
            elif not any(k in txt1 for k in cfg1["concl"]):
                st.error("❌ 감점: 주어진 첫 문장과 호응하는 올바른 '결론 방향성'이 명시되지 않음")
            else:
                st.success("✅ 문장 (1) 만점 처리 기준 충족! (의미 인정 통과)")
                score2 += 1.5
                
            # 문장 2 검사
            st.markdown(f"**🔹 문장 (2) 검증 [{method2}]**")
            cfg2 = current_data["m2"][method2]
            if not any(k in txt2 for k in cfg2["req"]):
                st.error(f"❌ 감점: [{method2}] 방법의 언어적 특성이나 필수 소재가 드러나지 않음 (의미 미달)")
            elif any(k in txt2 for k in cfg2["forbidden"]):
                st.error("❌ 감점: 타 설명 방법의 표현 형식과 혼용되어 오개념의 소지가 있음 (형식 위반)")
            elif not any(k in txt2 for k in cfg2["concl"]):
                st.error("❌ 감점: 주어진 첫 문장과 호응하는 올바른 '결론 방향성'이 명시되지 않음")
            else:
                st.success("✅ 문장 (2) 만점 처리 기준 충족! (의미 인정 통과)")
                score2 += 1.5
                
        st.metric("문항 2 획득 점수", f"{score2} / 3 점")

    # 가이드라인 인포박스
    st.markdown("---")
    with st.expander("💡 교사 참고용 출제 협의회 루브릭 안내 가이드"):
        st.info("본 자동 채점기는 용어의 완전 일치 여부 대신 '허용 범위' 규칙을 적용해 문장 안의 지식 구조를 추적합니다.\n단, 문항 2의 끝에 기재하는 괄호 표기 `(예시)` 등은 최종 출점 시 육안으로 한 번 더 검토해 주세요.")