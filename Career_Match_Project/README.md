# Career Match - 맞춤형 국내 기업 추천 웹앱

## 1. 프로젝트 소개
사용자의 학과(전공), 학점, 희망 직무, 보유 자격증, 어학 수준을 입력받아
CSV에 저장된 국내 기업 데이터와 비교하고 추천 점수를 계산하는 Streamlit 웹앱입니다.

## 2. 파일 구성
- `app.py`: Streamlit 웹 애플리케이션
- `companies.csv`: 기업별 산업 분야, 관련 전공, 직무, 참고값 등의 데이터
- `requirements.txt`: 실행에 필요한 Python 라이브러리

## 3. 로컬 실행 방법
1. Python을 설치합니다.
2. 터미널 또는 Anaconda Prompt에서 프로젝트 폴더로 이동합니다.
3. 아래 명령어를 실행합니다.

```bash
pip install -r requirements.txt
streamlit run app.py
```

4. 브라우저에서 표시되는 주소로 접속합니다.

## 4. 추천 점수 구성
- 전공 적합성: 40점
- 희망 직무 일치: 25점
- 학점 참고 점수: 15점
- 자격증 일치: 10점
- 어학 수준 일치: 10점

점수는 CSV 데이터에 입력된 키워드 및 내부 참고값을 바탕으로 계산됩니다.
실제 기업의 공식 채용 기준이나 합격 가능성을 의미하지 않습니다.

## 5. 데이터 수정 방법
`companies.csv`를 스프레드시트 프로그램으로 열어 기업을 추가하거나 수정할 수 있습니다.

- `company`: 기업명
- `industry`: 산업 분야
- `major_keywords`: 관련 전공 키워드 (여러 개는 세미콜론 `;`으로 구분)
- `job_keywords`: 관련 직무 키워드 (세미콜론으로 구분)
- `gpa_reference`: 앱 내부 시연용 학점 참고값
- `cert_keywords`: 관련 자격증 키워드 (세미콜론으로 구분)
- `language_reference`: 앱 내부 어학 참고 수준 (0~3)
- `region`: 주요 사업장 지역을 소개하는 참고 정보
- `description`: 기업 및 분야 설명
- `careers_url`: 공식 채용 페이지 주소를 직접 확인한 뒤 입력

## 6. 중요 안내
현재 CSV는 프로젝트 시연을 위한 예시 데이터입니다. 전공·직무 키워드와 학점·어학 참고값은
실제 채용 공고에서 확인한 공식 지원 조건이 아닙니다. 실제 서비스로 활용하려면 각 기업의
최신 채용 공고와 공식 직무 정보를 확인해 데이터를 갱신해야 합니다.
추천 점수는 진로 탐색을 돕기 위한 참고 지표이며 합격 가능성을 예측하지 않습니다.

## 7. Streamlit Cloud 배포
1. GitHub에 새 저장소를 만듭니다.
2. `app.py`, `companies.csv`, `requirements.txt`, `README.md`를 저장소에 업로드합니다.
3. Streamlit Community Cloud에서 GitHub 저장소를 연결합니다.
4. Main file path에 `app.py`를 지정하고 Deploy합니다.
