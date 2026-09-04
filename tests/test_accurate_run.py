import os
from accurate_engine import build_accurate_timeline

imgs = sorted([os.path.join('../images', f) for f in os.listdir('../images') if f.lower().endswith(('.png', '.jpg'))])
tl = build_accurate_timeline('../voiceover.mp3', imgs, '../transcribe.txt')
print(f"Engine successfully aligned {len(tl)} scenes!")
for i in range(12):
    s = tl[i]
    print(f"#{i+1:02d} [{s['start']:5.2f}s - {s['end']:5.2f}s | dur {s['duration']:4.2f}s] {s['image_name']} -> {s['script_line'][:50]}")
