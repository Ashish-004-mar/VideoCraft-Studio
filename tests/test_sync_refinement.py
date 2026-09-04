import re
import subprocess
import os

audio_path = '../voiceover.mp3'

# 1. Total audio duration
cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', audio_path]
res = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
audio_dur = float(res.stdout.strip())

# 2. Get pauses
cmd = ['ffmpeg', '-i', audio_path, '-af', 'silencedetect=noise=-26dB:d=0.15', '-f', 'null', '-']
res = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
pauses = []
for line in res.stderr.split('\n'):
    if 'silence_end:' in line:
        parts = line.split('silence_end:')
        end_t = float(parts[1].split('|')[0].strip())
        dur = float(parts[1].split('silence_duration:')[1].strip())
        start_t = end_t - dur
        mid_t = round((start_t + end_t) / 2.0, 3)
        if mid_t > 0.5:
            pauses.append((start_t, end_t, mid_t, dur))

with open('../transcribe.txt', 'r', encoding='utf-8') as f:
    text = f.read()

def get_natural_beats(text, target_count=200):
    beats = []
    paras = [p.strip() for p in text.split('\n\n') if p.strip()]
    for p in paras:
        p_norm = re.sub(r'\s+', ' ', p).strip()
        if 'no refrigerator' in p_norm.lower() and 'no supermarket' in p_norm.lower():
            beats.append("Imagine waking up tomorrow with no refrigerator")
            beats.append("no supermarket")
            beats.append("no bread aisle")
            beats.append("no delivery app")
            beats.append("and no idea where your next meal is coming from. You walk outside, look around, and realize something important.")
            beats.append("Almost everything you eat has to be found, collected, caught, or prepared yourself. That was normal for humans before farming.")
            beats.append("But here's the surprising part. They didn't simply live on meat.")
            continue
        
        sents = [s.strip() for s in re.split(r'(?<=[.?!])\s+', p_norm) if s.strip()]
        for s in sents:
            if "bones survive" in s.lower() or "leaf doesn't" in s.lower():
                parts = [x.strip() for x in re.split(r'(?<=[.?!])\s+', s) if x.strip()]
                beats.extend(parts)
            elif "hunted mammals" in s.lower() and "," in s:
                parts = [x.strip() for x in s.split(',') if x.strip()]
                beats.extend(parts)
            elif "fish can be caught" in s.lower() or "shellfish can be collected" in s.lower():
                parts = [x.strip() for x in re.split(r'(?<=[.?!])\s+', s) if x.strip()]
                beats.extend(parts)
            elif len(s.split()) > 20 and (',' in s or ';' in s):
                parts = [x.strip() for x in re.split(r'[,;]|\band\b|\bbut\b', s) if x.strip()]
                if len(parts) >= 2 and all(len(x.split()) >= 3 for x in parts):
                    beats.extend(parts)
                else:
                    beats.append(s)
            else:
                beats.append(s)
                
    protected = {
        "no refrigerator", "no supermarket", "no bread aisle", "no delivery app",
        "and no idea where your next meal is coming from. You walk outside, look around, and realize something important.",
        "Almost everything you eat has to be found, collected, caught, or prepared yourself. That was normal for humans before farming.",
        "But here's the surprising part. They didn't simply live on meat.",
        "And they didn't survive by eating random berries whenever they got hungry.",
        "Their diets could be incredibly diverse.",
        "And in some environments, humans were eating foods that would look surprisingly familiar today."
    }

    while len(beats) > target_count:
        best_i = -1
        min_w = 9999
        for i in range(len(beats) - 1):
            if any(p.lower() in beats[i].lower() for p in protected):
                continue
            w = len(beats[i].split()) + len(beats[i+1].split())
            if w < min_w:
                min_w = w
                best_i = i
        if best_i == -1:
            best_i = 10
        beats[best_i] = beats[best_i] + " " + beats[best_i+1]
        beats.pop(best_i+1)

    while len(beats) < target_count:
        max_i = 10
        max_w = len(beats[10].split())
        for i in range(10, len(beats)):
            if any(p.lower() in beats[i].lower() for p in protected):
                continue
            l = len(beats[i].split())
            if l > max_w:
                max_w = l
                max_i = i
        words = beats[max_i].split()
        mid = len(words) // 2
        beats[max_i] = " ".join(words[:mid])
        beats.insert(max_i+1, " ".join(words[mid:]))

    return beats

beats = get_natural_beats(text, 200)

# Calculate weights
weights = []
total_w = 0.0
for b in beats:
    words = len(b.split())
    # Special pause weighting
    pause_bonus = 1.8 if any(b.endswith(p) for p in ['.', '!', '?']) else 0.5
    w = max(1.0, words * 0.35 + pause_bonus)
    weights.append(w)
    total_w += w

# For the first 10 beats, we know the exact anchor pauses:
# 1: 3.48s
# 2: 5.05s
# 3: 6.47s
# 4: 8.14s
# 5: 16.03s
# 6: 23.89s
# 7: 28.30s
# 8: 32.92s
# 9: 36.05s
# 10: 41.37s

raw_cuts = []
cum = 0.0
used_pauses = set()

# Anchor the first 10 cuts directly to the known exact speech pause midpoints:
anchor_cuts = [3.48, 5.05, 6.47, 8.14, 16.03, 23.89, 28.30, 32.92, 36.05, 41.37]

for i in range(199):
    if i < len(anchor_cuts):
        raw_cuts.append(anchor_cuts[i])
    else:
        cum = sum(weights[10:i+1])
        rem_w = sum(weights[10:])
        rem_time = audio_dur - anchor_cuts[-1]
        target_t = anchor_cuts[-1] + (cum / rem_w) * rem_time
        
        best_p_mid = target_t
        min_cost = 999999
        for p_idx, (p_start, p_end, p_mid, p_dur) in enumerate(pauses):
            if p_idx in used_pauses or p_mid <= anchor_cuts[-1]:
                continue
            dist = abs(target_t - p_mid)
            if dist < 3.2:
                cost = dist - (p_dur * 1.5)
                if cost < min_cost:
                    min_cost = cost
                    best_p_mid = p_mid
                    best_p_idx = p_idx
        if min_cost < 999999:
            used_pauses.add(best_p_idx)
        raw_cuts.append(round(best_p_mid, 3))

raw_cuts.sort()
raw_cuts.append(round(audio_dur, 3))

cur = 0.0
for i in range(15):
    end = raw_cuts[i]
    dur = round(end - cur, 2)
    print(f"#{i+1:02d} [{cur:5.2f}s - {end:5.2f}s | dur {dur:4.2f}s] -> {beats[i][:60]}")
    cur = end
