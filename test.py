# import requests
# from requests.adapters import HTTPAdapter
# from urllib3.util.retry import Retry

# session = requests.Session()
# retry = Retry(connect=3, backoff_factor=0.5)
# adapter = HTTPAdapter(max_retries=retry)
# session.mount('http://', adapter)
# session.mount('https://', adapter)

# cookie = "_ga=GA1.1.576802881.1753224582; t_cookie=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdHJlYW1pbmciLCJzdWIiOiIwMTk4M2M1Ny05MDY0LTcxNTktOTk1Mi1mOWM2MTY1ZjY0ODQiLCJpYXQiOjE3NTU4OTUyNjl9.OIvgB_O1fNlSLLIy7dc3Izr6aKLYDOYTe-mEl2NsCqM; _ga_BJ0BKNBNE2=GS2.1.s1756753576$o44$g1$t1756754194$j58$l0$h0",
# ChatId = "01982829-7954-742a-b038-cd2a5a1355b4"

# send_data = {"content": 'эу'}

# request_id = session.post(f'https://chats-service.w.tv/api/v1/chats/{ChatId}/messages?user_lang=ru', headers={
#             "Cookie": cookie,
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/138.0.0.0 Safari/537.36"
#         }, data=send_data).json()["message"]["messageId"]

from bot.Regular import replace_word_in_text

print(replace_word_in_text(':W: а', before_bot=True))

