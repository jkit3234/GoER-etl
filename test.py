import urllib.request

API_KEY = "40c3b263d42f36b947935bcffe1d9d9724490788bac8ecd6bab150b5745ebf34"

url = f"https://apis.data.go.kr/B552657/ErmctInfoInqireService/getEmrrmRltmUsefulSckbdInfoInqire?serviceKey={API_KEY}&STAGE1=%EC%84%9C%EC%9A%B8&pageNo=1&numOfRows=10"

req = urllib.request.Request(url)
with urllib.request.urlopen(req) as response:
    result = response.read().decode("utf-8")
print(result[:500])