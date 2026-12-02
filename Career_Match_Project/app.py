import streamlit as st
import pandas as pd
from pathlib import Path

st.set_page_config(
    page_title="Career Match | 맞춤형 기업 추천",
    page_icon="🎯",
    layout="wide"
)

DATA_PATH = Path(__file__).parent / "companies.csv"

st.title("🎯 Career Match")
st.subheader("나의 전공과 역량에 맞는 국내 기업 찾기")
st.caption("학과 · 학점 · 희망 직무 · 자격증 · 어학 능력을 바탕으로 기업을 탐색하는 진로 지원 웹앱입니다.")

with st.expander("서비스 이용 안내", expanded=False):
    st.write(
        "이 서비스는 등록된 CSV 예시 데이터를 기준으로 기업과 직무의 관련성을 점수화합니다. "
        "추천 점수는 합격 가능성이나 실제 채용 결과를 예측하지 않습니다. "
        "학점·어학 기준은 시연을 위한 앱 내부 참고값이며, 실제 지원 전에는 반드시 기업의 최신 채용 공고를 확인하세요."
    )

@st.cache_data
def load_companies():
    if not DATA_PATH.exists():
        return pd.DataFrame()
    return pd.read_csv(DATA_PATH).fillna("")

def split_values(value):
    if value is None:
        return []
    return [item.strip().lower() for item in str(value).split(";") if item.strip()]

def calculate_match(row, major, job, gpa, certificates, language_level):
    # 1) 전공 적합성: 등록된 전공 키워드와 사용자 전공이 일치하는지 확인
    major_keywords = split_values(row["major_keywords"])
    major_match = any(
        keyword in major.lower() or major.lower() in keyword
        for keyword in major_keywords
    )
    major_score = 40 if major_match else 0

    # 2) 희망 직무: 직무 키워드와 일치하면 점수 부여
    job_keywords = split_values(row["job_keywords"])
    job_match = any(
        keyword in job.lower() or job.lower() in keyword
        for keyword in job_keywords
    )
    job_score = 25 if job_match else 0

    # 3) 학점: CSV의 내부 참고값을 기준으로 점수화 (공식 채용 기준 아님)
    try:
        gpa_reference = float(row["gpa_reference"])
    except (ValueError, TypeError):
        gpa_reference = 0

    if gpa_reference > 0:
        gpa_score = min(gpa / gpa_reference, 1.0) * 15
        gpa_note = f"앱 내부 참고 학점 {gpa_reference:.1f} 기준"
    else:
        gpa_score = 7.5
        gpa_note = "학점 참고값 미등록: 중간 점수 적용"

    # 4) 자격증: 선택한 자격증과 기업 데이터의 키워드가 겹치는지 확인
    certificate_keywords = split_values(row["cert_keywords"])
    matched_certificates = [
        cert for cert in certificates
        if any(cert.lower() in keyword or keyword in cert.lower()
               for keyword in certificate_keywords)
    ]
    cert_score = 10 if matched_certificates else 0

    # 5) 어학: 사용자의 자기평가 수준과 앱 내부 참고 수준 비교
    try:
        language_reference = int(row["language_reference"])
    except (ValueError, TypeError):
        language_reference = 0

    if language_reference <= 0:
        language_score = 5
        language_note = "어학 참고값 미등록"
    else:
        language_score = min(language_level / language_reference, 1.0) * 10
        language_note = f"앱 내부 참고 수준 {language_reference}/3"

    total = round(major_score + job_score + gpa_score + cert_score + language_score, 1)

    reasons = []
    if major_match:
        reasons.append("전공 분야 일치")
    if job_match:
        reasons.append("희망 직무 일치")
    if matched_certificates:
        reasons.append("보유 자격증 관련 키워드 일치")
    if gpa_reference > 0 and gpa >= gpa_reference:
        reasons.append("앱 내부 학점 참고값 충족")
    if language_reference > 0 and language_level >= language_reference:
        reasons.append("앱 내부 어학 참고 수준 충족")
    if not reasons:
        reasons.append("기업 데이터와 추가 비교가 필요")

    return {
        "score": total,
        "major_score": major_score,
        "job_score": job_score,
        "gpa_score": round(gpa_score, 1),
        "cert_score": cert_score,
        "language_score": round(language_score, 1),
        "matched_certificates": matched_certificates,
        "reasons": reasons,
        "gpa_note": gpa_note,
        "language_note": language_note,
    }

companies = load_companies()
if companies.empty:
    st.error("companies.csv 파일을 찾을 수 없거나 데이터가 비어 있습니다. app.py와 같은 폴더에 CSV 파일을 넣어 주세요.")
    st.stop()

st.markdown("### 1. 나의 정보 입력")

major_options = [
    "화학공학", "화학", "생명공학", "기계공학", "전기전자공학",
    "컴퓨터공학", "산업공학", "경영학", "경제학", "환경공학",
    "신소재공학", "조선해양공학", "기타(직접 입력)"
]
job_options = [
    "연구개발", "생산관리", "품질관리", "공정기술", "영업·마케팅",
    "데이터 분석", "소프트웨어 개발", "설비·기계", "환경·안전",
    "경영지원"
]
certificate_options = [
    "화공기사", "위험물산업기사", "산업안전기사", "품질경영기사",
    "정보처리기사", "컴퓨터활용능력", "전기기사", "일반기계기사",
    "대기환경기사", "수질환경기사", "보유 자격증 없음"
]
language_options = {
    "선택 안 함": 0,
    "기초": 1,
    "중급": 2,
    "상급": 3
}

with st.form("profile_form"):
    col1, col2 = st.columns(2)
    with col1:
        major_choice = st.selectbox("학과 / 전공", major_options)
        if major_choice == "기타(직접 입력)":
            major = st.text_input("전공명을 입력하세요", placeholder="예: 식품공학")
        else:
            major = major_choice
        gpa = st.number_input("전체 평점 (4.5 만점)", min_value=0.0, max_value=4.5, value=3.5, step=0.1)
        job = st.selectbox("희망 직무", job_options)
    with col2:
        certificates = st.multiselect(
            "보유 자격증",
            certificate_options,
            help="여러 개를 선택할 수 있습니다."
        )
        language_label = st.selectbox("어학 능력 (자기평가)", list(language_options.keys()))
        st.caption("어학 수준은 시연용 0~3 단계로 입력됩니다. 실제 공인어학 점수와는 다릅니다.")

    submitted = st.form_submit_button("맞춤 기업 추천받기", type="primary", use_container_width=True)

if submitted:
    if not major.strip():
        st.warning("학과 또는 전공을 입력해 주세요.")
        st.stop()

    selected_certificates = [c for c in certificates if c != "보유 자격증 없음"]
    language_level = language_options[language_label]

    results = []
    for _, row in companies.iterrows():
        result = calculate_match(row, major, job, gpa, selected_certificates, language_level)
        results.append({
            "company": row["company"],
            "industry": row["industry"],
            "jobs": row["job_keywords"],
            "region": row["region"],
            "description": row["description"],
            "careers_url": row["careers_url"],
            **result
        })

    result_df = pd.DataFrame(results).sort_values("score", ascending=False).head(5)

    st.markdown("---")
    st.markdown("### 2. 맞춤 기업 추천 결과")
    st.write(f"**{major} / 평점 {gpa:.1f} / 희망 직무: {job}** 조건으로 분석한 결과입니다.")

    if result_df.empty:
        st.info("조건에 맞는 기업 데이터가 없습니다. companies.csv에 기업 정보를 추가해 주세요.")
    else:
        top_score = result_df.iloc[0]["score"]
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("추천 기업 수", f"{len(result_df)}개")
        metric2.metric("가장 높은 추천 점수", f"{top_score:.1f}점")
        metric3.metric("분석 대상 기업", f"{len(companies)}개")

        for rank, (_, item) in enumerate(result_df.iterrows(), start=1):
            with st.container(border=True):
                left, right = st.columns([4, 1])
                with left:
                    st.markdown(f"#### {rank}. {item['company']}")
                    st.write(f"**산업 분야:** {item['industry']}")
                    st.write(f"**관련 직무:** {item['jobs'].replace(';', ', ')}")
                    st.write(f"**주요 정보:** {item['description']}")
                    st.write("**추천 이유:** " + " · ".join(item["reasons"]))
                    if item["matched_certificates"]:
                        st.write("**일치한 자격증:** " + ", ".join(item["matched_certificates"]))
                    if item["careers_url"]:
                        st.markdown(f"[채용 정보 확인하기]({item['careers_url']})")
                    else:
                        st.caption("채용 홈페이지 링크는 CSV에 추가할 수 있습니다.")
                with right:
                    st.metric("추천 점수", f"{item['score']:.1f}/100")
                with st.expander("점수 상세 보기"):
                    st.write(f"- 전공 적합성: {item['major_score']}/40")
                    st.write(f"- 희망 직무: {item['job_score']}/25")
                    st.write(f"- 학점 참고 점수: {item['gpa_score']}/15 ({item['gpa_note']})")
                    st.write(f"- 자격증 일치: {item['cert_score']}/10")
                    st.write(f"- 어학 참고 점수: {item['language_score']}/10 ({item['language_note']})")

        st.markdown("### 추천 점수 비교")
        chart_df = result_df[["company", "score"]].set_index("company")
        st.bar_chart(chart_df)

        st.info(
            "주의: 추천 점수는 이 앱에 등록된 키워드와 예시 기준을 바탕으로 계산한 탐색용 지표입니다. "
            "실제 합격 가능성, 기업의 공식 학점 제한 또는 채용 우대사항을 의미하지 않습니다."
        )
else:
    st.markdown("---")
    st.markdown("### 2. 추천 서비스 이용 방법")
    st.write("위 입력창에 정보를 작성한 다음 **맞춤 기업 추천받기** 버튼을 누르면 추천 결과가 표시됩니다.")
    st.write("현재 예시 데이터에는 여러 산업 분야의 국내 기업 정보가 들어 있습니다. 프로젝트 진행 중 CSV 파일을 직접 수정해 기업을 추가할 수 있습니다.")

st.markdown("---")
st.caption("Career Match | 수업 프로젝트용 프로토타입")
