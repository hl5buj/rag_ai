# 🤖 RAG AI - Text-to-SQL Engine

자연어 질문을 SQL 쿼리로 자동 변환하여 데이터베이스를 조회하는 AI 기반 시스템

## 📋 목차

- [프로젝트 소개](#-프로젝트-소개)
- [주요 기능](#-주요-기능)
- [기술 스택](#-기술-스택)
- [설치 방법](#-설치-방법)
- [사용 방법](#-사용-방법)
- [프로젝트 구조](#-프로젝트-구조)
- [예제](#-예제)
- [라이선스](#-라이선스)

## 🎯 프로젝트 소개

**RAG AI Text-to-SQL Engine**은 OpenAI GPT 모델을 활용하여 자연어 질문을 SQL 쿼리로 변환하는 시스템입니다. 데이터베이스 지식이 없는 사용자도 일상 언어로 데이터를 조회할 수 있도록 지원합니다.

### 핵심 가치

- 🗣️ **자연어 인터페이스**: SQL을 몰라도 데이터 조회 가능
- 🔒 **보안 강화**: SELECT 쿼리만 허용하여 데이터 안정성 보장
- 🎯 **높은 정확도**: GPT-4를 활용한 정확한 쿼리 생성
- 📊 **자동 분석**: 조회 결과를 자연어로 설명

## ✨ 주요 기능

### 1. 자연어 → SQL 변환
```
"개발팀 직원 목록 보여줘" → SELECT * FROM employees WHERE department_id = 1
```

### 2. 스키마 인식
- 데이터베이스 구조 자동 분석
- 테이블 관계 파악 (외래키)
- 컬럼 타입 및 제약조건 인식

### 3. 보안 기능
- ✅ SELECT 쿼리만 허용
- ❌ DROP, DELETE, UPDATE 등 위험 명령 차단
- ✅ SQL Injection 방지

### 4. 지능형 답변
- 쿼리 결과를 자연어로 설명
- 숫자 포맷팅 (천 단위 콤마)
- 요약 및 인사이트 제공

## 🛠 기술 스택

### Core
- **Python 3.8+**
- **PostgreSQL**: 관계형 데이터베이스
- **OpenAI GPT-4**: 자연어 처리 및 SQL 생성

### Libraries
```
openai         # GPT API 연동
psycopg2       # PostgreSQL 드라이버
python-dotenv  # 환경변수 관리
```

## 📦 설치 방법

### 1. 저장소 클론
```bash
git clone https://github.com/hl5buj/rag_ai.git
cd rag_ai
```

### 2. 가상환경 생성 (권장)
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 3. 의존성 설치
```bash
pip install openai psycopg2-binary python-dotenv
```

### 4. 환경변수 설정
`.env` 파일을 생성하고 다음 내용을 입력:

```env
# OpenAI API
OPENAI_API_KEY=your_openai_api_key_here

# PostgreSQL Database
DB_HOST=localhost
DB_PORT=5432
DB_NAME=liontech_db
DB_USER=postgres
DB_PASSWORD=your_password_here
```

### 5. 데이터베이스 초기화
```bash
python database_setup.py
```

## 🚀 사용 방법

### 기본 사용

```python
from text_to_sql_engine import TextToSQLEngine

# 엔진 초기화
engine = TextToSQLEngine()

# 자연어 질문
result = engine.query_and_answer("전체 직원 수는?")

print(result['answer'])
# 출력: "전체 직원은 12명입니다."

engine.close()
```

### 대화형 모드

```bash
python test_text_to_sql.py
```

대화형 모드에서는 다음과 같이 자유롭게 질문할 수 있습니다:

```
💬 질문: 개발팀에서 연봉이 5000만원 이상인 직원은?
📝 생성된 SQL:
SELECT * FROM employees WHERE department_id = 1 AND salary >= 50000000

✅ 3개 결과 조회
💡 답변: 개발팀에서 연봉이 5,000만원 이상인 직원은 이사자, 박코드, 최프로 총 3명입니다.
```

## 📁 프로젝트 구조

```
rag_ai/
├── README.md                    # 프로젝트 문서
├── LICENSE                      # MIT 라이선스
├── .gitignore                   # Git 제외 파일
│
├── database_setup.py            # 데이터베이스 스키마 및 샘플 데이터 생성
├── text_to_sql_engine.py       # 핵심 Text-to-SQL 엔진
├── text_to_sql_concept.py      # 기본 개념 데모
├── test_text_to_sql.py          # 테스트 및 대화형 모드
│
└── demo/                        # 추가 데모
    ├── function_call_db.py      # Function Calling 예제
    └── lotto_info_get.py        # API 연동 예제
```

### 주요 파일 설명

#### `text_to_sql_engine.py`
Text-to-SQL의 핵심 엔진으로 다음 기능을 포함:
- `natural_language_to_sql()`: 자연어 → SQL 변환
- `execute_query()`: SQL 실행
- `query_and_answer()`: 질문 → 답변 전체 프로세스

#### `database_setup.py`
샘플 데이터베이스 구축:
- 5개 테이블 (departments, employees, products, orders, order_items)
- 실습용 샘플 데이터 자동 생성

#### `test_text_to_sql.py`
테스트 및 실행:
- 기본 쿼리 테스트
- 복잡한 쿼리 테스트
- 대화형 모드

## 💡 예제

### 간단한 조회
```python
# Q: 전체 직원 수는?
# SQL: SELECT COUNT(*) FROM employees
# A: 전체 직원은 12명입니다.
```

### 조건 필터링
```python
# Q: 재고가 10개 미만인 제품은?
# SQL: SELECT * FROM products WHERE stock < 10
# A: LionTech Security와 LionTech Analytics, 총 2개 제품의 재고가 10개 미만입니다.
```

### 집계 및 그룹화
```python
# Q: 부서별 평균 연봉은?
# SQL: SELECT d.name, AVG(e.salary) FROM employees e 
#      JOIN departments d ON e.department_id = d.id 
#      GROUP BY d.name
# A: 부서별 평균 연봉은 개발팀 65,500,000원, 영업팀 54,333,333원...
```

### 날짜 계산
```python
# Q: 이번 달에 입사한 직원은?
# SQL: SELECT * FROM employees 
#      WHERE hire_date >= DATE_TRUNC('month', CURRENT_DATE)
# A: 이번 달에 입사한 직원은 김라이언, 최프로, 임계약 총 3명입니다.
```

## 🔧 고급 설정

### 커스텀 데이터베이스 연결

```python
import os
os.environ['DB_HOST'] = 'your_host'
os.environ['DB_NAME'] = 'your_database'

engine = TextToSQLEngine()
```

### GPT 모델 변경

`text_to_sql_engine.py`에서 모델을 수정:

```python
# GPT-4o-mini (기본)
model="gpt-4o-mini"

# GPT-4 (더 정확하지만 비용 증가)
model="gpt-4"
```

## 🧪 테스트

### 전체 테스트 실행
```bash
python test_text_to_sql.py
```

### 특정 테스트만 실행
```python
from test_text_to_sql import test_basic_queries

test_basic_queries()  # 기본 쿼리만 테스트
```

## 🛡️ 보안 고려사항

1. **쿼리 제한**: SELECT 쿼리만 허용
2. **키워드 차단**: DROP, DELETE, INSERT 등 차단
3. **환경변수**: API 키 및 DB 비밀번호를 `.env`로 관리
4. **SQL Injection 방지**: 파라미터 바인딩 사용

## 📈 향후 개발 계획

- [ ] 웹 인터페이스 (Streamlit/Gradio)
- [ ] 쿼리 히스토리 저장
- [ ] 다중 데이터베이스 지원 (MySQL, SQLite)
- [ ] 시각화 자동 생성 (그래프, 차트)
- [ ] 음성 인터페이스

## 🤝 기여

기여는 언제나 환영합니다! 다음 절차를 따라주세요:

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다. 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 👤 작성자

**hl5buj**
- GitHub: [@hl5buj](https://github.com/hl5buj)

## 🙏 감사의 말

- OpenAI for GPT API
- PostgreSQL Community
- Python Community

---

⭐ 이 프로젝트가 도움이 되었다면 Star를 눌러주세요!
