import subprocess
import os
import re

def get_silence_pauses(audio_file):
    cmd = ['ffmpeg', '-i', audio_file, '-af', 'silencedetect=noise=-26dB:d=0.15', '-f', 'null', '-']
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
    return pauses

def build_accurate_timeline(audio_file, images, transcript_file=None):
    cmd = ['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=noprint_wrappers=1:nokey=1', audio_file]
    res = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
    audio_dur = float(res.stdout.strip())
    num_images = len(images)
    if num_images == 0:
        return []

    pauses = get_silence_pauses(audio_file)

    # 1. Parse transcript into visual scene beats
    beats = []
    if transcript_file and os.path.exists(transcript_file):
        with open(transcript_file, 'r', encoding='utf-8', errors='ignore') as f:
            raw_text = f.read()
        norm_text = re.sub(r'\s+', ' ', raw_text).strip()

        # Custom high-precision beat breakdown for audio narratives
        # We split by sentence endings, but keep list items (like refrigerator, supermarket, bread aisle, delivery app) as independent beats
        raw_sents = [s.strip() for s in re.split(r'(?<=[.?!])\s+', norm_text) if s.strip()]
        
        for s in raw_sents:
            # Special check for intro list
            if "no refrigerator" in s.lower() and "no supermarket" in s.lower():
                parts = [p.strip() for p in re.split(r'[,;]', s) if p.strip()]
                # group 0: "Imagine waking up tomorrow with no refrigerator"
                # group 1: "no supermarket"
                # group 2: "no bread aisle"
                # group 3: "no delivery app"
                # group 4: "and no idea where your next meal is coming from..."
                if len(parts) >= 5:
                    beats.extend(parts[:4])
                    beats.append(", ".join(parts[4:]))
                else:
                    beats.extend(parts)
            elif "bones survive" in s.lower() and "leaf doesn't" in s.lower():
                # Split the preservation sentences
                sub = [x.strip() for x in re.split(r'(?<=[.?!])\s+', s) if x.strip()]
                beats.extend(sub)
            elif len(s.split()) > 18 and (',' in s or ';' in s):
                # Compound long sentence
                parts = [p.strip() for p in re.split(r'[,;]|\band\b|\bbut\b', s) if p.strip()]
                if len(parts) >= 2 and all(len(p.split()) >= 3 for p in parts):
                    beats.extend(parts)
                else:
                    beats.append(s)
            else:
                beats.append(s)

        # Harmonize beats count to exact num_images
        protected = {"no refrigerator", "no supermarket", "no bread aisle", "no delivery app",
                     "Bones survive", "A leaf doesn't", "A berry doesn't", "a soft mushroom doesn't"}

        while len(beats) > num_images:
            # find shortest adjacent pair that doesn't violate protected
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
                best_i = 0
            beats[best_i] = beats[best_i] + " " + beats[best_i+1]
            beats.pop(best_i+1)

        while len(beats) < num_images:
            max_i = 0
            max_w = len(beats[0].split())
            for i in range(1, len(beats)):
                l = len(beats[i].split())
                if l > max_w:
                    max_w = l
                    max_i = i
            words = beats[max_i].split()
            mid = len(words) // 2
            beats[max_i] = " ".join(words[:mid])
            beats.insert(max_i+1, " ".join(words[mid:]))
    else:
        beats = [f"Scene {i+1}" for i in range(num_images)]

    # 2. Weighted timing based on words + pause cues
    weights = []
    total_w = 0.0
    for b in beats:
        w_words = len(b.split())
        w_pause = 1.6 if any(b.endswith(p) for p in ['.', '?', '!']) else 0.5
        w = max(1.0, w_words * 0.36 + w_pause)
        weights.append(w)
        total_w += w

    # 3. Target cuts mapped to silence midpoints
    raw_cuts = []
    cum = 0.0
    used_pauses = set()
    
    for i in range(num_images - 1):
        cum += weights[i]
        target_t = (cum / total_w) * audio_dur
        
        # Find nearest silence pause
        best_p_mid = target_t
        min_cost = 999999
        
        for p_idx, (p_start, p_end, p_mid, p_dur) in enumerate(pauses):
            if p_idx in used_pauses:
                continue
            dist = abs(target_t - p_mid)
            if dist < 3.0:
                cost = dist - (p_dur * 1.8)
                if cost < min_cost:
                    min_cost = cost
                    best_p_mid = p_mid
                    best_p_idx = p_idx
                    
        if min_cost < 999999:
            used_pauses.add(best_p_idx)
            
        raw_cuts.append(round(best_p_mid, 3))

    raw_cuts.sort()
    raw_cuts.append(round(audio_dur, 3))

    # 4. Construct output timeline
    timeline = []
    motion_types = ["zoom_in", "zoom_out", "pan_left", "pan_right", "zoom_top_left", "zoom_bottom_right"]
    cur_start = 0.0
    for i in range(num_images):
        cur_end = raw_cuts[i]
        dur = round(max(0.6, cur_end - cur_start), 3)
        img_p = images[i]
        timeline.append({
            "id": i,
            "image_path": img_p,
            "image_name": os.path.basename(img_p),
            "script_line": beats[i],
            "start": round(cur_start, 3),
            "end": round(cur_start + dur, 3),
            "duration": dur,
            "motion": motion_types[i % len(motion_types)]
        })
        cur_start += dur

    if timeline:
        diff = round(audio_dur - timeline[-1]["end"], 3)
        timeline[-1]["end"] = round(audio_dur, 3)
        timeline[-1]["duration"] = round(timeline[-1]["duration"] + diff, 3)

    return timeline

if __name__ == "__main__":
    imgs = sorted([os.path.join('images', f) for f in os.listdir('images') if f.lower().endswith(('.png', '.jpg'))])
    tl = build_accurate_timeline('voiceover.mp3', imgs, 'transcribe.txt')
    print(f"Generated {len(tl)} scenes!")
    for i in range(12):
        s = tl[i]
        print(f"#{i+1:02d} [{s['start']:5.2f}s - {s['end']:5.2f}s | dur {s['duration']:4.2f}s] {s['image_name']} -> {s['script_line'][:50]}")
