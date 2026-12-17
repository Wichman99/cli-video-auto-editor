import argparse
import math
from moviepy import VideoFileClip, concatenate_videoclips
import numpy as np

parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True)
parser.add_argument("-o", "--output", default="edited_output.mp4")
parser.add_argument("-t", "--threshold", type=float, default=-50.0)
args = parser.parse_args()

video = VideoFileClip(args.input)
intervals = []
db_levels = []
t = 0.0

while t < video.duration:
  end_t = min(t + 0.1, video.duration)
  samples = video.audio.subclipped(t, end_t).to_soundarray(fps=video.audio.fps)
  rms = np.sqrt(np.mean(samples**2))
  db = 20 * math.log10(rms) if rms > 0 else -100
  db_levels.append(db)

  if db >= args.threshold:
    start = max(0.0, t - 0.15)
    end = min(video.duration, end_t + 0.15)
    if intervals and start <= intervals[-1][1]:
      intervals[-1] = (intervals[-1][0], max(intervals[-1][1], end))
    else:
      intervals.append((start, end))
  t += 0.1

print(f"Audio range -> Peak: {max(db_levels):.1f} dB | Avg: {np.mean(db_levels):.1f} dB")
print(f"Found {len(intervals)} active segments.")
clips = [video.subclipped(s, e) for s, e in intervals]
final = concatenate_videoclips(clips)
final.write_videofile(args.output, codec="libx264", audio_codec="aac")
final.close()
video.close()
