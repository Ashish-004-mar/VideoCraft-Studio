import os
from video_engine import VideoEngine

eng = VideoEngine()
imgs = sorted([os.path.join('../images', f) for f in os.listdir('../images') if f.endswith('.png')])
tl = eng.calculate_accurate_timeline(imgs, '../voiceover.mp3', transcript_path='../transcribe.txt')
print(f"Timeline length: {len(tl)}")
for i in range(12):
    s = tl[i]
    print(f"#{i+1:02d} [{s['start']:5.2f}s - {s['end']:5.2f}s | dur {s['duration']:4.2f}s] {s['image_name']} -> {s['script_line'][:55]}")
