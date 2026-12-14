import subprocess, os, json, wave
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
LEAD, GAP, END = 0.5, 0.5, 4.0

SEGS = [
    ("01", "scene-01", "My reflection moves one second before I do. Today, I tried to beat him."),
    ("02", "scene-02", "I jumped. He was already in the air. I turned. He was already facing me."),
    ("03", "scene-11", "I clapped. His hands met before mine. I laughed. He was already done."),
    ("04", "scene-03", "I covered the mirror, counted to three, tore the cloth away. He was waiting. Smiling."),
    ("05", "scene-12", "I closed my eyes and counted to ten. He was counting on his fingers. Nine. Eight."),
    ("06", "scene-04", "By noon, it was not one second anymore."),
    ("07", "scene-13", "In a shop window, a stranger's reflection lagged normally. Mine tapped the glass from inside."),
    ("08", "scene-13", "Everyone else gets three seconds of warning. I get none."),
    ("09", "scene-05", "He reached for my phone before it rang. Then he waved at my mother."),
    ("10", "scene-14", "My mother smiled at him, not at me. She said, you look happier today."),
    ("11", "scene-06", "I had not decided to answer. My hand was already moving."),
    ("12", "scene-07", "Rule three. Never follow a movement you did not start."),
    ("13", "scene-15", "I sat on my hands like a child. My legs stood up anyway."),
    ("14", "scene-07", "But my feet were already in the hallway. I never chose to walk."),
    ("15", "scene-16", "I tried to turn back. He kept walking, and the hallway pulled me after him."),
    ("16", "scene-08", "He led me down the stairs, to a floor I have never visited."),
    ("17", "scene-08", "My building has four floors. I counted six landings."),
    ("18", "scene-09", "I knocked on a door I recognized. Nobody answered. He knocked back, from inside."),
    ("19", "scene-09", "Every door was closed. Except one. My number was on it."),
    ("20", "scene-17", "Inside, I heard my own voice reading the rules. Rule one. Rule two."),
    ("21", "scene-10", "Inside, the mirror was already uncovered. He held up two fingers."),
    ("22", "scene-10", "He smiled like he was proud of me. Like I had learned to follow."),
    ("23", "scene-10", "The counter says minus two. Tomorrow, he chooses where we go."),
    ("24", "scene-03", "Tonight, I cover every mirror I own. Tomorrow, I learn if that stops him."),
    ("25", "scene-10", "Follow, if you want to see what he does next."),
]

def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))

timeline, t = [], LEAD
for vo, img, text in SEGS:
    d = dur(os.path.join(BASE, "vo_final", vo + ".mp3"))
    timeline.append({"vo": vo, "img": img, "text": text, "start": round(t,3), "dur": round(d,3), "end": round(t+d,3)})
    t += d + GAP
total = t - GAP + END
print("total", total)
json.dump({"lead":LEAD,"gap":GAP,"end":END,"total":round(total,3),"segments":timeline},
          open(os.path.join(BASE,"timeline.json"),"w"), indent=1)

N = int(total*SR)
vo_track = np.zeros(N, dtype=np.float64)
for seg in timeline:
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",os.path.join(BASE,"vo_final",seg["vo"]+".mp3"),
                                   "-ac","1","-ar",str(SR),"-f","f32le","-"])
    a = np.frombuffer(raw, dtype=np.float32).astype(np.float64)
    rms = np.sqrt(np.mean(a**2)) or 1
    a *= (10**(-20/20)) / rms
    s = int(seg["start"]*SR)
    vo_track[s:s+len(a)] += a[:max(0,N-s)]

tt = np.arange(N)/SR
bed = (0.55*np.sin(2*np.pi*55*tt) + 0.30*np.sin(2*np.pi*82.41*tt) + 0.18*np.sin(2*np.pi*110*tt)
       + 0.10*np.sin(2*np.pi*164.81*tt + 0.7*np.sin(2*np.pi*0.05*tt)))
bed *= 0.75 + 0.25*np.sin(2*np.pi*0.07*tt)
act = (np.abs(vo_track) > 0.01).astype(np.float64)
k = int(0.25*SR)
act = np.convolve(act, np.ones(k)/k, mode="same")
duck = 1.0 - 0.65*np.clip(act*3, 0, 1)
bed *= duck * 0.16
bed[:SR] *= np.linspace(0,1,SR); bed[-2*SR:] *= np.linspace(1,0,2*SR)

mix = vo_track + bed

def add(at, sig, gain=1.0):
    s = int(at*SR); e = min(N, s+len(sig)); mix[s:e] += sig[:e-s]*gain

rng = np.random.default_rng(11)
# tick clicks at counter beats: seg1, seg4 leading, seg6 one second, seg12 minus one
for at in [timeline[0]["start"]+0.1, timeline[5]["start"]+0.8, timeline[20]["start"]+1.6,
           timeline[22]["start"]+1.4]:
    n = int(0.03*SR); click = rng.standard_normal(n)*np.exp(-np.arange(n)/(0.004*SR))
    add(at, click, 0.10)
# glass crack at seg 11 (MY TURN)
n = int(0.5*SR); crack = rng.standard_normal(n)*np.exp(-np.arange(n)/(0.08*SR))
crack = np.diff(np.concatenate([[0], crack]))
add(timeline[20]["start"]+2.4, crack, 0.35)
# heartbeat last segments
for at in [timeline[19]["start"]+1.0, timeline[19]["start"]+2.0, timeline[20]["start"]+0.8,
           timeline[20]["start"]+1.8, timeline[22]["start"]+0.6, timeline[22]["start"]+1.6]:
    n = int(0.22*SR); th = np.sin(2*np.pi*52*np.arange(n)/SR)*np.exp(-np.arange(n)/(0.06*SR))
    add(at, th, 0.30)

mix = np.clip(mix*0.6, -0.98, 0.98)
stereo = np.stack([mix, mix], axis=1)
with wave.open(os.path.join(BASE,"mix_raw.wav"),"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo*32767).astype(np.int16).tobytes())
print("mix_raw written", total)
