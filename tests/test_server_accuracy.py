import requests

res = requests.post('http://127.0.0.1:8000/api/quick-load')
data = res.json()
print("Success:", data.get('success'))
timeline = data.get('timeline', [])
print(f"Timeline scenes count: {len(timeline)}")
for item in timeline[:12]:
    print(f"#{item['id']+1:02d} [{item['start']:4.1f}s - {item['end']:4.1f}s | dur {item['duration']:4.1f}s] {item['image_name']} -> {item.get('script_line','')[:40]}")
