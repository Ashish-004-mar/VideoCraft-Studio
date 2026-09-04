import time
import requests
import subprocess
import os

print("Testing VideoEngine imports and logic...")
from video_engine import VideoEngine

engine = VideoEngine()
dur = engine.get_audio_duration("../voiceover.mp3")
print(f"Audio duration test: {dur:.2f}s (OK)")

images = [os.path.join("../images", f"{i:03d}.png") for i in range(1, 4)]
timeline = engine.calculate_timeline(images, 12.0)
print(f"Calculated {len(timeline)} scenes for 12.0s: (OK)")
for item in timeline:
    print(f"  Scene #{item['id']+1}: {item['image_name']} [{item['start']}s - {item['end']}s] ({item['motion']})")

print("\nAll engine checks passed successfully!")
