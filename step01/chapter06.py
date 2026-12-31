conversation = [
    {"role": "system", "content": "너는 사내 규정 도우미다."},
    {"role": "user", "content": "연차는 며칠이야?"},
    {"role": "assistant", "content": "입사 1년 이상이면 연 15일이다."},
    {"role": "user", "content": "출장비 한도는?"},
    {"role": "assistant", "content": "식비 30,000원, 숙박비 100,000원이다."},
]


# message = conversation[1]

# if message["role"] == "user":
#     print("사용자 질문이다")


#     role = "assistant"

# if role == "user":
#     prefix = "👤"
# elif role == "assistant":
#     prefix = "🤖"
# else:
#     prefix = "⚙️"

# print(prefix)



# user_input = "   "

# if not user_input.strip():
#     print("질문을 입력해 주세요.")



# for message in conversation:
#     print(message["role"], ":", message["content"])

# for i, message in enumerate(conversation):
#     print(i, message["role"])


# for message in conversation:
#     if message["role"] == "system":
#         continue                      # 이번 차례는 건너뛴다
#     if message["role"] == "user":
#         print(f"👤 {message['content']}")
#     else:
#         print(f"🤖 {message['content']}")



# 기본
for m in conversation:
    if m["role"] == "assistant":
        print(f"🤖 {m['content']}")

for m in conversation:
    if m["role"] == "assistant":
        print(f"로봇 {m['content']}")


# 확장
long_roles = [m["role"] for m in conversation if len(m["content"]) >= 10]
print(long_roles)      # ['system', 'assistant', 'assistant']


# 도전 — step01/parrot.py (3절의 파일을 고친다)
banned = ["비밀번호", "주민번호", "계좌"]
conversation = []

while True:
    user_input = input("👤 ").strip()
    if user_input == "종료":
        break
    if user_input == "기록":
        for m in conversation:
            print(f"   [{m['role']}] {m['content']}")
        continue
    if any(word in user_input for word in banned):
        print("🤖 민감한 정보는 입력하지 마세요.")
        continue
    conversation.append({"role": "user", "content": user_input})
    reply = f"'{user_input}'라고 하셨네요."
    conversation.append({"role": "assistant", "content": reply})
    print(f"🤖 {reply}")