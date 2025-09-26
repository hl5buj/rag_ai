# database_setup.py

import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
import random

load_dotenv()

class LionTechDatabase:
    """LionTech 실습 데이터베이스"""

    def __init__(self):
        self.connection = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
            database=os.getenv("DB_NAME", "liontech_db"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "password")
        )
        self.cursor = self.connection.cursor()

    def create_schema(self):
        """스키마 생성"""

        print("🔨 테이블 생성 중...")

        # 기존 테이블 삭제
        self.cursor.execute("""
            DROP TABLE IF EXISTS order_items CASCADE;
            DROP TABLE IF EXISTS orders CASCADE;
            DROP TABLE IF EXISTS products CASCADE;
            DROP TABLE IF EXISTS employees CASCADE;
            DROP TABLE IF EXISTS departments CASCADE;
        """)

        # 부서 테이블
        self.cursor.execute("""
            CREATE TABLE departments (
                id SERIAL PRIMARY KEY,
                name VARCHAR(50) UNIQUE NOT NULL,
                budget INTEGER
            );
        """)

        # 직원 테이블
        self.cursor.execute("""
            CREATE TABLE employees (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                department_id INTEGER REFERENCES departments(id),
                position VARCHAR(50),
                salary INTEGER,
                hire_date DATE,
                email VARCHAR(100)
            );
        """)

        # 제품 테이블
        self.cursor.execute("""
            CREATE TABLE products (
                id SERIAL PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                category VARCHAR(50),
                price INTEGER,
                stock INTEGER
            );
        """)

        # 주문 테이블
        self.cursor.execute("""
            CREATE TABLE orders (
                id SERIAL PRIMARY KEY,
                customer_name VARCHAR(100),
                product_id INTEGER REFERENCES products(id),
                quantity INTEGER,
                order_date DATE,
                total_amount INTEGER
            );
        """)

        self.connection.commit()
        print("✅ 테이블 생성 완료")

    def insert_sample_data(self):
        """샘플 데이터 삽입"""

        print("📝 샘플 데이터 삽입 중...")

        # 부서 데이터
        departments = [
            ("개발팀", 150000000),
            ("영업팀", 100000000),
            ("마케팅팀", 80000000),
            ("인사팀", 60000000),
            ("재무팀", 70000000)
        ]

        for dept in departments:
            self.cursor.execute(
                "INSERT INTO departments (name, budget) VALUES (%s, %s)",
                dept
            )

        # 직원 데이터 (다양한 입사일)
        today = datetime.now().date()
        employees = [
            # 개발팀 (dept_id = 1)
            ("김라이언", 1, "주니어 개발자", 45000000, today - timedelta(days=10)),  # 이번달
            ("이사자", 1, "시니어 개발자", 80000000, today - timedelta(days=400)),
            ("박코드", 1, "팀장", 95000000, today - timedelta(days=800)),
            ("최프로", 1, "주니어 개발자", 42000000, today - timedelta(days=5)),   # 이번달

            # 영업팀 (dept_id = 2)
            ("강세일즈", 2, "영업 매니저", 70000000, today - timedelta(days=500)),
            ("윤거래", 2, "영업 사원", 48000000, today - timedelta(days=100)),
            ("임계약", 2, "영업 사원", 45000000, today - timedelta(days=20)),      # 이번달

            # 마케팅팀 (dept_id = 3)
            ("한광고", 3, "마케팅 매니저", 65000000, today - timedelta(days=300)),
            ("정홍보", 3, "마케팅 사원", 43000000, today - timedelta(days=60)),

            # 인사팀 (dept_id = 4)
            ("오인사", 4, "인사 팀장", 72000000, today - timedelta(days=900)),

            # 재무팀 (dept_id = 5)
            ("유회계", 5, "재무 팀장", 75000000, today - timedelta(days=600)),
            ("장재무", 5, "회계사", 55000000, today - timedelta(days=200))
        ]

        for emp in employees:
            self.cursor.execute("""
                INSERT INTO employees (name, department_id, position, salary, hire_date, email)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (*emp, f"{emp[0]}@liontech.com"))

        # 제품 데이터
        products = [
            ("LionTech Pro", "Software", 150000, 50),
            ("LionTech Basic", "Software", 50000, 120),
            ("LionTech Cloud", "Service", 30000, 999),
            ("LionTech Mobile", "App", 10000, 200),
            ("LionTech Security", "Software", 80000, 5),    # 재고 부족
            ("LionTech Analytics", "Software", 120000, 8),  # 재고 부족
            ("LionTech Support", "Service", 20000, 999)
        ]

        for prod in products:
            self.cursor.execute("""
                INSERT INTO products (name, category, price, stock)
                VALUES (%s, %s, %s, %s)
            """, prod)

        # 주문 데이터 (최근 주문들)
        customers = ["삼성전자", "LG전자", "SK텔레콤", "네이버", "카카오", "쿠팡"]

        for i in range(20):
            customer = random.choice(customers)
            product_id = random.randint(1, 7)
            quantity = random.randint(1, 10)
            days_ago = random.randint(0, 30)
            order_date = today - timedelta(days=days_ago)

            # 가격 계산
            self.cursor.execute("SELECT price FROM products WHERE id = %s", (product_id,))
            price = self.cursor.fetchone()[0]
            total = price * quantity

            self.cursor.execute("""
                INSERT INTO orders (customer_name, product_id, quantity, order_date, total_amount)
                VALUES (%s, %s, %s, %s, %s)
            """, (customer, product_id, quantity, order_date, total))

        self.connection.commit()
        print("✅ 샘플 데이터 삽입 완료")

    def close(self):
        """연결 종료"""
        self.cursor.close()
        self.connection.close()

# 데이터베이스 초기화
if __name__ == "__main__":
    db = LionTechDatabase()
    try:
        db.create_schema()
        db.insert_sample_data()
        print("🎉 데이터베이스 준비 완료!")
    finally:
        db.close()
