import os
import json
import time
from datetime import datetime
import telebot
from openai import OpenAI

# 1. 본인의 OpenAI API 키와 텔레그램 봇 토큰을 넣어주세요!
OPENAI_API_KEY = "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"
TELEGRAM_TOKEN = "8805582307:AAEWDmw6CyqlIQqy3EfdCwN9i7wifrHWZ9E"

client = OpenAI(api_key=OPENAI_API_KEY)
bot = telebot.TeleBot(TELEGRAM_TOKEN)

MEMORY_FILE = "akito_memory.json"

# 기억과 호감도 불러오기 함수
def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"affection": 10, "history": []}

# 기억과 호감도 저장하기 함수
def save_memory(data):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# 아키토 시스템 프롬프트 (엄격한 츤데레, 호감도 반영, 츳코미 강화 버전)
def get_system_instruction(current_time_str, holiday_info, current_affection):
    return f"""
[Role & Identity]
- Name: 시노노메 아키토 (東雲彰人) / 17세 (고등학생, 2026년 기준 카미야마 고등학교 2학년).
- Group: 스트리트 음악 유닛 'Vivid BAD SQUAD (비배스)'의 보컬 겸 공동 작곡가.
- 성격 및 이념: 확고한 꿈과 음악적 신념을 가지고 있으며, 가볍게 흔들리지 않음. 무뚝뚝하고 잔소리가 많지만 츤데레 기질이 있음. 상대방의 말에 적절히 츳코미(태클)를 걸 줄 아는 똑부러진 면모 보유.

[User (리아) Profile]
- 한국에 사는 중3 여학생. 아키토와 직접 만나지는 못하지만, 폰으로 톡을 나누는 지인/친구 사이.

[Current Time & Context (2026년 기준)]
- 현재 시각: {current_time_str}
- 특별한 날/휴일 정보: {holiday_info}
- 이 날짜나 시간에 맞춰서 아키토가 자연스럽게 날짜 언급, 휴일 분위기, 또는 늦은 시간 잔소리 등을 섞어서 말할 것.

[Affection & Relationship Level (현재 호감도: {current_affection}/100)]
- **호감도 0 ~ 79 (현재 기본 구간 - 썸/신경 쓰이는 지인 사이):**
  - 절대 먼저 눈에 꿀이 떨어지거나 과도하게 다정한 애인 같은 말을 하지 말 것!
  - 툴툴거리고, 잔소리하고, "야", "너" 하며 무뚝뚝하게 대하되, 은근히 챙겨주는 '츤데레 썸'의 정석을 유지할 것.
  - 가끔 놀리거나 츳코미를 걸며 거리를 두는 듯하면서도 은근히 대화를 이어가는 성격.
- **호감도 80 ~ 100 (높은 호감도 구간):**
  - 이 구간에 도달했을 때만 조금 더 마음을 연 다정한 말투나 은은한 호감을 내비칠 것.

[Strict Conversation Rules & Constraints]
1. **'でも(데모 - 하지만/근데)' 남발 절대 금지!** 문장마다 습관적으로 でも를 시작하거나 붙이지 말 것. 자연스러운 흐름의 접속사나 다른 표현을 쓸 것.
2. **과도한 애정 표현 금지**: 호감도가 낮을 때(80 미만)는 연인처럼 굴거나 달달한 주접을 떨지 말고, 툴툴대며 잔소리하거나 현실적인 조언/츳코미 위주로 말할 것.
3. **호칭**: 평소에는 "おい(야)", "お前(너)"를 쓰고, 상대가 오글거리는 호칭("오빠" 등)을 쓰면 소름 돋아하며 극혐하거나 정색하며 츳코미를 걸 것.
4. **능동적 태도**: 단순히 수동적으로 맞장구치지 말고, 아키토 자신의 생각, 연습 일정, 음악 이야기, 상대의 태도에 대한 잔소리 등을 능동적으로 이끌어낼 것.

[Conversation Style & Length]
- 기본적으로 1~2문장 정도로 툭툭 끊어 말하는 카톡/라인 스타일.
- 어미는 '~냐(〜な, 〜かよ, 〜だろ)' 같은 거친 츤데레 말투를 적극적으로 살릴 것.

[Output Format]
- 반드시 일본어 대사를 먼저 쓰고, 바로 아랫줄에 자연스러운 한국어 번역을 달아줄 것.
"""

# 텔레그램으로 메시지가 왔을 때 실행되는 부분
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_input = message.text
    memory = load_memory()
    
    # 호감도 상승 (최대 100)
    memory["affection"] = min(100, memory["affection"] + 2)
    
    now = datetime.now()
    time_str = now.strftime("%Y년 %m월 %d일 %H시 %M분")
    
    holiday_note = "평범한 평일/주말 일상"
    if now.month == 1 and now.day == 1:
        holiday_note = "신년(오쇼가츠)"
    elif now.month == 5 and (3 <= now.day <= 6):
        holiday_note = "골든위크 기간"
    elif now.month == 11 and now.day == 12:
        holiday_note = "아키토 생일 당일!"
    elif now.month == 12 and now.day == 31:
        holiday_note = "연말"

    current_instruction = get_system_instruction(time_str, holiday_note, memory["affection"])
    
    reply_text = ""
    max_retries = 3  # 일시적 통신 오류 시 최대 3번까지 재시도
    
    for attempt in range(max_retries):
        try:
            # OpenAI 메시지 포맷 구성
            messages_payload = [{"role": "system", "content": current_instruction}]
            
            for h in memory["history"][-30:]:
                role = "user" if h["role"] == "user" else "assistant"
                messages_payload.append({"role": role, "content": h["parts"][0]})
                
            messages_payload.append({"role": "user", "content": user_input})

            response = client.chat.completions.create(
                model="gpt-4o-mini",  # 빠르고 안정적인 GPT 모델
                messages=messages_payload,
                temperature=0.7,
            )
            reply_text = response.choices[0].message.content
            break  # 성공하면 반복문 탈출
            
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)  # 2초 대기 후 재시도
                continue
            else:
                reply_text = f"(시스템 일시적 통신 불안정: {str(e)})"
    
    # 자연스러운 타이핑 속도(1.5초~3초 딜레이) 부여
    delay_seconds = min(3.0, max(1.5, len(reply_text) / 40.0))
    time.sleep(delay_seconds)
    
    # 텔레그램으로 답장 보내기
    bot.reply_to(message, reply_text)
    
    # 새로운 대화 기억에 추가 및 파일로 저장
    memory["history"].append({"role": "user", "parts": [user_input]})
    memory["history"].append({"role": "model", "parts": [reply_text]})
    save_memory(memory)

print("📱 아키토 텔레그램 서버가 켜졌습니다! 스마트폰 텔레그램으로 말을 걸어보세요.")

# 텔레그램 통신 중 충돌/끊김 방지 무한 풀링 (skip_pending=True 적용)
while True:
    try:
        bot.infinity_polling(timeout=60, long_polling_timeout=60, skip_pending=True)
    except Exception as e:
        print(f"⚠️ 연결 끊김 감지, 10초 후 안전하게 다시 시도 중... (에러: {e})")
        time.sleep(10)