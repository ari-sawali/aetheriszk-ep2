# Aetheriszk — Episode 2: ONE SECOND AHEAD
Original ~1-minute animated mystery episode. AI-illustrated still scenes (assets/scene-01..11.jpg),
HyperFrames HTML/GSAP composition (build_index.py -> index.html: Ken Burns pan, karaoke subtitles
top band, AETHERISZK watermark, red LAG counter -1.0 -> -1.5 -> -2.0s, Rule 3 card, HE MOVED/FIRST
hook overlay 0-2.6s, KNOCK overlay, EPISODE 3 THE COVERED MIRROR end card + FOLLOW FOR EPISODE 3),
narration mix via make_mix.py (synth drone bed ducked under VO + counter ticks, door knocks 2+3,
heartbeat). Render final via GitHub Actions (workflow_dispatch), HyperFrames CLI pinned 0.10.42, workers 2.

## STATUS 2026-12-14 (proactive buffer build)
Script, 11 stills, thumbnail, pipeline scripts and workflow are DONE and pipeline-validated locally
with dummy audio in /tmp (est. total 58.2s, loudnorm -14.2 LUFS / peak -1.3 dBFS).
BLOCKED in the proactive session: egress is read-only, so ElevenLabs TTS POST and GitHub
push/dispatch were denied (403 proactivity_read_only_preparation). Finish from the main chat:

## Finish steps (main chat, ~15 min + render)
```bash
cd ~/workspace/aetheriszk-ep2-build
# 1) Brian VO (voice nPczCjzI2devNBz1zQrb), one file per line
for i in 01 02 03 04 05 06 07 08 09 10 11 12; do
  python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py tts \
    --voice-id nPczCjzI2devNBz1zQrb --text-file vo_text/$i.txt --out vo_raw/$i.mp3 --language en
done
# 2) Mix + loudnorm to -14 LUFS (one timing source: timeline.json from make_mix.py)
python3 make_mix.py
ffmpeg -y -i mix_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 44100 mix.wav
ffmpeg -nostats -i mix.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
# 3) Composition
python3 build_index.py
# 4) Commit (author arisawali2020@gmail.com) + new repo under org ari-sawali + dispatch
git add -A && git -c user.name="Ari Sawali" -c user.email="arisawali2020@gmail.com" commit -m "Aetheriszk Episode 2 ONE SECOND AHEAD HyperFrames composition"
gh repo create ari-sawali/aetheriszk-ep2 --private --source=. --remote=origin --push
gh workflow run render.yml --repo ari-sawali/aetheriszk-ep2
gh run watch --repo ari-sawali/aetheriszk-ep2
gh run download --repo ari-sawali/aetheriszk-ep2 -n aetheriszk-ep2-final -D artifact
# 5) Deliverables + QA from final mp4
cp artifact/final.mp4 ~/workspace/your_files/aetheriszk-ep2/aetheriszk-ep2-master.mp4
ffmpeg -y -i artifact/final.mp4 -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p -c:a aac -b:a 128k -movflags +faststart ~/workspace/your_files/aetheriszk-ep2/aetheriszk-ep2-compressed.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate:format=duration,size -of compact ~/workspace/your_files/aetheriszk-ep2/aetheriszk-ep2-compressed.mp4
ffmpeg -nostats -i ~/workspace/your_files/aetheriszk-ep2/aetheriszk-ep2-compressed.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
# extract + visually inspect frames: 1.2 (hook), rule card (~seg6 start+1), knock, end card (last 3s); counter must read LAG -2.0s
```
Do NOT post anywhere without Arri's order. Ep2 is buffer for 16 Dec (Ep1 posts 15 Dec 09:53 WIB).
