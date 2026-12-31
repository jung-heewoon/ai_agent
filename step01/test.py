# 네이버 검색 API 예제 - 블로그 검색
import os
import sys
import urllib.request
import json

client_id = "5ZVSY6k06TO2UNTdua0g"
client_secret = "qDGN8j9CQl"
encText = urllib.parse.quote("김치")
url = "https://openapi.naver.com/v1/search/blog?query=" + encText # JSON 결과
# url = "https://openapi.naver.com/v1/search/blog.xml?query=" + encText # XML 결과
request = urllib.request.Request(url)
request.add_header("X-Naver-Client-Id",client_id)
request.add_header("X-Naver-Client-Secret",client_secret)
response = urllib.request.urlopen(request)
rescode = response.getcode()
if(rescode==200):
    response_body = response.read()
    # print(response_body.decode('utf-8'))
else:
    print("Error Code:" + rescode)


import html
import json
import re
import urllib.request


# 2. JSON 문자열을 파이썬 딕셔너리(dict)로 변환
data = json.loads(response_body)

# 텍스트 정제 함수 (태그, ..., HTML 특수문자 제거)
def clean_text(text):
    if not text:
        return ""
    text = html.unescape(text)  # &quot;, &amp; 등 특수문자 복원
    text = re.sub(r"<[^>]+>", "", text)  # <b>, </b> 등 모든 HTML 태그 제거
    text = text.replace("...", "")  # ... 제거 (필요 시 공백 " "으로 변경 가능)
    return text.strip()

# 정제 함수를 거쳐서 title 추출
titles = [clean_text(item.get("title")) for item in data.get("items", [])]

for title in titles:
    print(title)


