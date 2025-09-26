import psycopg2
from os import getenv
from dotenv import load_dotenv
from openai import OpenAI
import json
load_dotenv()

# DB connection
connection = psycopg2.connect(
    host=getenv("DB_HOST"),
    database=getenv("DB_NAME"),
    user=getenv("DB_USER"),
    password=getenv("DB_PASSWORD"),
    port=getenv("DB_PORT")
)
cursor = connection.cursor()

# client 생성
client = OpenAI(api_key=getenv("OPENAI_API_KEY"))
# 함수 정의
def query_database(query):
    cursor.execute(query)
    return cursor.fetchall()
# tools - query_database
tools = [
    {
        "type": "function",
        "function": {
            "name": "query_database",
            "description": """query를 통해 Database를 조회합니다.
                                CREATE TABLE public.departments (
                                    id serial4 NOT NULL,
                                    "name" varchar(50) NOT NULL,
                                    budget int4 NULL,
                                    CONSTRAINT departments_name_key UNIQUE (name),
                                    CONSTRAINT departments_pkey PRIMARY KEY (id)
                                );
                                CREATE TABLE public.employees (
                                    id serial4 NOT NULL,
                                    "name" varchar(100) NOT NULL,
                                    department_id int4 NULL,
                                    "position" varchar(50) NULL,
                                    salary int4 NULL,
                                    hire_date date NULL,
                                    email varchar(100) NULL,
                                    CONSTRAINT employees_pkey PRIMARY KEY (id)
                                );
                                CREATE TABLE public.orders (
                                    id serial4 NOT NULL,
                                    customer_name varchar(100) NULL,
                                    product_id int4 NULL,
                                    quantity int4 NULL,
                                    order_date date NULL,
                                    total_amount int4 NULL,
                                    CONSTRAINT orders_pkey PRIMARY KEY (id)
                                );
                                CREATE TABLE public.products (
                                    id serial4 NOT NULL,
                                    "name" varchar(100) NOT NULL,
                                    category varchar(50) NULL,
                                    price int4 NULL,
                                    stock int4 NULL,
                                    CONSTRAINT products_pkey PRIMARY KEY (id)
                                );
            """,
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "db조회를 위해 수행할 쿼리문"
                    }
                },
                "required": ["query"]
            }
        }
    }
]

messages = [{"role": "system", "content": "당신은 도움이 되는 AI 어시스턴트입니다."},
            {"role": "user", "content": input("질문은?")}
            ]

response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=tools,
        tool_choice="auto"  # AI가 자동으로 판단
    )
message = response.choices[0].message

# 함수 호출이 필요한 경우
if message.tool_calls:
    print("🔧 AI가 도구를 사용합니다...")

    for tool_call in message.tool_calls:
        function_name = tool_call.function.name
        arguments = json.loads(tool_call.function.arguments)

        print(f"  → {function_name} 호출: {arguments}")

        # 실제 함수 실행
        if function_name == "query_database":
            result = query_database(arguments["query"])
        else:
            result = "알 수 없는 함수"

        print(f"  → 결과: {result}")

        # 결과를 다시 AI에게 전달
        messages.append(message)  # AI의 함수 호출 요청
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(result)
        })

final_response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )

print(final_response.choices[0].message.content)