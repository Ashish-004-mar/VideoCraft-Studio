import urllib.request
import json

req_data = json.dumps({
    'images_folder': 'd:\\Antigravity\\AntiG_Down\\images',
    'audio_path': 'd:\\Antigravity\\AntiG_Down\\voiceover.mp3',
    'transcript_path': 'd:\\Antigravity\\AntiG_Down\\transcribe.txt'
}).encode('utf-8')

req = urllib.request.Request(
    'http://localhost:8000/api/analyze-paths',
    data=req_data,
    headers={'Content-Type': 'application/json'}
)
res = urllib.request.urlopen(req)
data = json.loads(res.read())

print("API response received!")
print(f"Images count: {data['images_count']}")
print(f"Audio duration: {data['audio_duration']:.2f}s")
print(f"Message: {data['message']}")

for i in range(10):
    t = data['timeline'][i]
    print(f"#{i+1:02d} [{t['start']:5.2f}s - {t['end']:5.2f}s | dur {t['duration']:4.2f}s] {t['image_name']} -> {t['script_line'][:55]}")

# Now reset back so browser starts clean
req_reset = urllib.request.Request('http://localhost:8000/api/reset', data=b'', headers={'Content-Type': 'application/json'})
urllib.request.urlopen(req_reset)
print("Project state reset cleanly for browser testing!")
