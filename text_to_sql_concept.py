# text_to_sql_concept.py

class TextToSQLConcept:
    """Text-to-SQL 개념 설명"""

    def how_it_works(self):
        """작동 방식"""

        example = {
            "질문": "이번 달 입사한 개발팀 직원은?",

            "처리_과정": [
                "1. 자연어 이해: '이번 달', '입사', '개발팀', '직원' 키워드 파악",
                "2. 스키마 참조: employees 테이블과 departments 테이블 확인",
                "3. SQL 생성: 조건에 맞는 쿼리 작성",
                "4. 실행: 데이터베이스에서 실제 조회",
                "5. 응답: 결과를 자연어로 변환"
            ],

            "생성된_SQL": """
                SELECT e.*
                FROM employees e
                JOIN departments d ON e.department_id = d.id
                WHERE d.name = '개발팀'
                  AND e.hire_date >= DATE_TRUNC('month', CURRENT_DATE)
            """,

            "장점": "어떤 질문이든 즉시 SQL로 변환 가능!"
        }

        return example
