# a = "큰따옴표"
# b = '작은따옴표'
# c = """여러 줄을
# 그대로 담는다"""

# print(a)
# print(b)
# print(c)

# print("첫 줄\n둘째 줄\t탭")

# title = "제2조 (연차 휴가)"

# print(len(title))     # 글자 수
# print(title[0])       # 첫 글자
# print(title[-1])      # 마지막 글자
# print(title[0:3])     # 0번부터 3번 앞까지
# print(title[4:])      # 4번부터 끝까지

# a = len
# print(a(title))


# user_input = "   연차는 며칠이야?   "

# print("[" + user_input + "]")
# print("[" + user_input.strip() + "]")


# line = "입사 1년 이상 직원은 연 15일의 연차가 부여된다."

# print("연차" in line)
# print("출장" in line)
# print(line.startswith("입사"))
# print(line.find("15일"))
# print(line.replace("15일", "20일"))



# keywords = "연차, 출장, 보안, 교육"
# words = keywords.split(", ")
# print(words)
# print(" / ".join(words))


# name = "규정 도우미"
# company = "에이랩"
# days = 15

# print(f"안녕하세요. {company}의 {name}입니다.")
# print(f"연차는 {days}일, 반차로 쓰면 {days * 2}번이다.")


# cost = 0.9299999999999999
# price = 1000000

# print(f"비용: {cost:.2f}달러")
# print(f"교육비 한도: {price:,}원")
# print(f"[{'user':>10}]")
# print(f"[{'user':<10}]")


# company = "에이랩"
# name = "규정 도우미"

# system_prompt = f"""너는 {company}의 {name}다.
# 아래 규칙을 지켜라.
# 1. 사내 규정에 있는 내용만 답한다.
# 2. 모르면 모른다고 답한다."""

# print(system_prompt)


# **기본** — `text = "제 비밀번호는 abc123 입니다"`에서 비밀번호를 `******`로 가린 문장을 출력한다.

# **확장** — `header = "제3조 (출장)"`에서 조항 번호(`제3조`)와 제목(`출장`)을 따로 뽑아 `제3조 / 출장`으로 출력한다. (힌트: `split`, `strip("()")`)

# **도전** — role과 content를 받아 대화 기록처럼 한 줄로 출력한다. role은 9칸 오른쪽 정렬로 맞춰 줄이 가지런히 보이게 한다.

text = "제 비밀번호는 abc123 입니다"
print(text.replace("abc123", "******"))


header = "제3조 (출장)"
header = header.replace("(", "")
header = header.replace(")", "")
slice_word = header.split(" ")
print(" / ".join(slice_word))


role = "user"
content = "연차는 며칠이야?"
print(f"[{role:>9}] {content}")

role = "assistant"
content = "입사 1년 이상이면 연 15일이다."
print(f"[{role:>9}] {content}")