# test_text_to_sql.py

from datetime import datetime
from database_setup import LionTechDatabase
from text_to_sql_engine import TextToSQLEngine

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
