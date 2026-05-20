import urllib.request

API_KEY = "40c3b263d42f36b947935bcffe1d9d9724490788bac8ecd6bab150b5745ebf34"

url = f"https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEgytBassInfoInqire?serviceKey={API_KEY}&pageNo=1&numOfRows=5"

req = urllib.request.Request(url)
with urllib.request.urlopen(req) as response:
    result = response.read().decode("utf-8")

# wgs84 있는지만 확인
if "wgs84Lat" in result:
    print("위도/경도 있음!")
else:
    print("위도/경도 없음!")

print(result)