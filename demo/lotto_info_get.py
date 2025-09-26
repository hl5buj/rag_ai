# demo/lotto_info_get.py
# 외부의 Open API를 함수로 정의하고, LLM이 필요에 따라 호출하도록 구현해 본것임
# 아래 URL에서 회차를 입력하면 해당 회차의 로또 당첨번호를 반환해 준다. 마지막의 903은 회차를 의미함
# https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo=903

import os
import json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv
import requests

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# 사용할 함수 정의
def get_lotto_number(drwNo):
    result = requests.get(f"https://www.dhlottery.co.kr/common.do?method=getLottoNumber&drwNo={drwNo}")
    return result.json()

# llm호출할때 정의한 함수를 넣기
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_lotto_number",
            "description": "회차를 입력하면 해당 회차 날짜와 당첨자 정보를 반환합니다.",
            "parameters": {
                "type": "object",
                "properties": {
                    "drwNo": {
                        "type": "string",
                        "description": "회차 (예: 903)"
                    }
                },
                "required": ["drwNo"]
            }
        }
    }
]
# llm은 함수 호출 필요에 따라 "함수"를 호출
messages = [{"role": "user", "content": "로또 1100회차 일자와 당첨번호는?"}]

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)
message=response.choices[0].message

if message.tool_calls:
    # 호출된 함수를 실행
    for tool_call in message.tool_calls:
        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)
        if tool_name == "get_lotto_number":
            tool_result = get_lotto_number(tool_args["drwNo"])
        else:
            tool_result = None
        messages.append(message)
        messages.append({
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": str(tool_result)
        })
    response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )
    print(response.choices[0].message.content)
else:
    print(message.content)

# 함수가 호출되면, 해당 함수를 실행
# 그 결과를 다시 llm에 전달
# llm은 전달된 결과를 바탕으로 응답을 생성