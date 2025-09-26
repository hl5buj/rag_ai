# text_to_sql_engine.py

from openai import OpenAI
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from typing import Dict, List, Any
import json
from database_setup import LionTechDatabase
from datetime import datetime

load_dotenv()

class TextToSQLEngine:
    """Text-to-SQL 엔진"""

    def __init__(self):
        # OpenAI 클라이언트
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

        # 데이터베이스 연결
        self.connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "liontech_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "password"),
            port=os.getenv("DB_PORT", "5432")
        )

        # 스키마 정보 로드
        self.schema = self._load_schema()

    def _load_schema(self) -> str:
        """데이터베이스 스키마 정보 로드"""

        cursor = self.connection.cursor()

        # 테이블 정보 조회
        cursor.execute("""
            SELECT
                table_name,
                column_name,
                data_type,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema = 'public'
            ORDER BY table_name, ordinal_position;
        """)

        # 스키마 정보 구성
        schema_info = "데이터베이스 스키마:\n\n"
        current_table = None

        for row in cursor.fetchall():
            table, column, dtype, nullable = row

            if table != current_table:
                current_table = table
                schema_info += f"\n테이블: {table}\n"

            null_info = "NULL 가능" if nullable == 'YES' else "NOT NULL"
            schema_info += f"  - {column}: {dtype} ({null_info})\n"

        # 외래키 정보
        cursor.execute("""
            SELECT
                tc.table_name,
                kcu.column_name,
                ccu.table_name AS foreign_table,
                ccu.column_name AS foreign_column
            FROM information_schema.table_constraints AS tc
            JOIN information_schema.key_column_usage AS kcu
                ON tc.constraint_name = kcu.constraint_name
            JOIN information_schema.constraint_column_usage AS ccu
                ON ccu.constraint_name = tc.constraint_name
            WHERE tc.constraint_type = 'FOREIGN KEY';
        """)

        schema_info += "\n외래키 관계:\n"
        for row in cursor.fetchall():
            schema_info += f"  - {row[0]}.{row[1]} → {row[2]}.{row[3]}\n"

        cursor.close()
        return schema_info

    def natural_language_to_sql(self, question: str) -> str:
        """자연어를 SQL로 변환"""

        prompt = f"""
당신은 PostgreSQL 전문가입니다. 사용자의 질문을 SQL 쿼리로 변환하세요.
SQL쿼리만 반환하세요. ```이나 sql키워드는 없이 반환하세요.
ex) select * from employees;

{self.schema}

규칙:
1. SELECT 쿼리만 생성 (INSERT, UPDATE, DELETE 금지)
2. 필요한 경우 JOIN 사용
3. 한국어 조건은 정확한 값으로 변환
4. 날짜 계산시 PostgreSQL 함수 사용
5. SQL 쿼리만 반환 (설명 없이)

현재 날짜: {datetime.now().date()}

질문: {question}

SQL:
"""

        response = self.client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "PostgreSQL 쿼리 생성 전문가"},
                {"role": "user", "content": prompt}
            ],
            temperature=0  # 정확성을 위해 0
        )

        sql = response.choices[0].message.content.strip()

        # 기본 보안 검증
        sql = self._validate_sql(sql)

        return sql

    def _validate_sql(self, sql: str) -> str:
        """SQL 보안 검증"""

        # 세미콜론 제거 (여러 쿼리 방지)
        sql = sql.replace(";", "")

        # 위험한 키워드 체크
        dangerous = ["DROP", "DELETE", "INSERT", "UPDATE", "ALTER", "CREATE", "TRUNCATE"]
        sql_upper = sql.upper()
        sql_upper = sql_upper.replace(";", "").replace("```", "").replace("SQL", "").replace("\n", "").strip()
        for keyword in dangerous:
            if keyword in sql_upper:
                raise ValueError(f"❌ 위험한 SQL 키워드 감지: {keyword}")

        # SELECT로 시작하는지 확인
        if not sql_upper.strip().startswith("SELECT"):
            raise ValueError("❌ SELECT 쿼리만 허용됩니다")

        return sql

    def execute_query(self, sql: str) -> List[Dict]:
        """SQL 실행"""

        cursor = self.connection.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute(sql)
            results = cursor.fetchall()
            return results
        except Exception as e:
            raise Exception(f"쿼리 실행 오류: {e}")
        finally:
            cursor.close()

    def format_results(self, results: List[Dict]) -> str:
        """결과를 보기 좋게 포맷팅"""

        if not results:
            return "조회된 데이터가 없습니다."

        # 테이블 형식으로 출력
        columns = list(results[0].keys())

        # 헤더
        output = "| " + " | ".join(columns) + " |\n"
        output += "|" + "|".join(["---"] * len(columns)) + "|\n"

        # 데이터 (최대 10행)
        for row in results[:10]:
            values = [str(row[col]) if row[col] is not None else "NULL"
                     for col in columns]
            output += "| " + " | ".join(values) + " |\n"

        if len(results) > 10:
            output += f"\n... 외 {len(results) - 10}개 행"

        return output

    def query_and_answer(self, question: str) -> Dict[str, Any]:
        """질문을 받아 SQL 실행 후 답변 생성"""

        try:
            # 1. SQL 생성
            print(f"🤔 질문 분석 중...")
            sql = self.natural_language_to_sql(question)
            print(f"📝 생성된 SQL:\n{sql}\n")

            # 2. 쿼리 실행
            print(f"🔍 데이터베이스 조회 중...")
            results = self.execute_query(sql)
            print(f"✅ {len(results)}개 결과 조회\n")

            # 3. 결과 포맷팅
            formatted = self.format_results(results)

            # 4. 자연어 답변 생성
            answer_prompt = f"""
                            질문: {question}

                            SQL 쿼리:
                            {sql}

                            조회 결과:
                            {formatted}

                            위 결과를 바탕으로 질문에 친절하게 답변하세요.
                            숫자는 천 단위 콤마를 넣어 읽기 쉽게 표시하세요.
                            """

            response = self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "데이터 분석 결과를 설명하는 어시스턴트"},
                    {"role": "user", "content": answer_prompt}
                ]
            )

            answer = response.choices[0].message.content

            return {
                "success": True,
                "question": question,
                "sql": sql,
                "row_count": len(results),
                "results": results[:5],  # 처음 5개만
                "answer": answer
            }

        except Exception as e:
            return {
                "success": False,
                "question": question,
                "error": str(e),
                "answer": f"죄송합니다. 오류가 발생했습니다: {e}"
            }

    def close(self):
        """연결 종료"""
        self.connection.close()
# test_text_to_sql.py

from datetime import datetime

def test_basic_queries():
    """기본 쿼리 테스트"""

    print("=" * 60)
    print("🧪 Text-to-SQL 기본 테스트")
    print("=" * 60)

    engine = TextToSQLEngine()

    # 테스트 질문들
    basic_questions = [
        "전체 직원 수는?",
        "개발팀 직원 목록 보여줘",
        "재고가 10개 미만인 제품은?",
        "가장 비싼 제품 3개는?"
    ]

    for q in basic_questions:
        print(f"\n💬 질문: {q}")
        print("-" * 50)

        result = engine.query_and_answer(q)

        if result["success"]:
            print(f"📊 조회: {result['row_count']}개 행")
            print(f"💡 답변: {result['answer']}")
        else:
            print(f"❌ 오류: {result['error']}")

    engine.close()

def test_complex_queries():
    """복잡한 쿼리 테스트"""

    print("\n" + "=" * 60)
    print("🧪 Text-to-SQL 복잡한 쿼리 테스트")
    print("=" * 60)

    engine = TextToSQLEngine()

    complex_questions = [
        "이번 달에 입사한 직원은?",
        "부서별 평균 연봉은?",
        "개발팀에서 연봉이 5000만원 이상인 직원은?",
        "최근 일주일간 주문 총액은?",
        "제품별 총 판매 수량 TOP 5는?"
    ]

    for q in complex_questions:
        print(f"\n💬 질문: {q}")
        print("-" * 50)

        result = engine.query_and_answer(q)

        if result["success"]:
            print(f"📊 조회: {result['row_count']}개 행")
            print(f"💡 답변: {result['answer']}")
        else:
            print(f"❌ 오류: {result['error']}")

    engine.close()

def interactive_mode():
    """대화형 모드"""

    print("\n" + "=" * 60)
    print("🤖 Text-to-SQL 대화형 모드")
    print("데이터베이스에 대해 자유롭게 질문하세요!")
    print("종료: quit")
    print("=" * 60)

    engine = TextToSQLEngine()

    while True:
        question = input("\n💬 질문: ")

        if question.lower() == 'quit':
            break

        print("-" * 50)
        result = engine.query_and_answer(question)

        if result["success"]:
            print(f"💡 답변: {result['answer']}")
        else:
            print(f"❌ 오류: {result['error']}")

    engine.close()
    print("\n👋 안녕히 가세요!")

# 실행
if __name__ == "__main__":
    # 1. 데이터베이스 초기화
    print("🔧 데이터베이스 초기화...")
    db = LionTechDatabase()
    db.create_schema()
    db.insert_sample_data()
    db.close()

    # 2. 기본 테스트
    test_basic_queries()

    # 3. 복잡한 쿼리 테스트
    test_complex_queries()

    # 4. 대화형 모드
    interactive_mode()
