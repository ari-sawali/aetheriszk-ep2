import subprocess, os, json, wave
import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
SR = 44100
LEAD, GAP, END = 0.5, 0.7, 4.0

SEGS = [
    ("01", "scene-01", "He moved first this morning. I woke up, and my hand was already reaching."),
    ("02", "scene-02", "So I kept my promise. Today, I follow him."),
    ("03", "scene-03", "In the kitchen, he poured the coffee. I just held the cup."),
    ("04", "scene-04", "At the door, he picked the left shoe. I never start with the left."),
    ("05", "scene-05", "Every window on the street showed him half a step ahead."),
    ("06", "scene-06", "Rule three. Never follow a movement you did not start."),
    ("07", "scene-07", "I broke it anyway. I wanted to see where he was going."),
    ("08", "scene-08", "He turned down an alley I do not remember. Behind me, the street was gone."),
    ("09", "scene-09", "At the end stood a door. My door. But the number was wrong."),
    ("10", "scene-10", "He knocked twice. Something inside knocked back three times."),
    ("11", "scene-11", "The counter says minus two. Tomorrow, I cover every mirror."),
    ("12", "scene-11", "Follow, if you want to see what knocks next."),
]

def dur(p):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",p]))

timeline, t = [], LEAD
for vo, img, text in SEGS:
    d = dur(os.path.join(BASE, "vo_raw", vo + ".mp3"))
    timeline.append({"vo": vo, "img": img, "text": text, "start": round(t,3), "dur": round(d,3), "end": round(t+d,3)})
    t += d + GAP
total = t - GAP + END
print("total", total)
json.dump({"lead":LEAD,"gap":GAP,"end":END,"total":round(total,3),"segments":timeline},
          open(os.path.join(BASE,"timeline.json"),"w"), indent=1)

N = int(total*SR)
vo_track = np.zeros(N, dtype=np.float64)
for seg in timeline:
    raw = subprocess.check_output(["ffmpeg","-v","error","-i",os.path.join(BASE,"vo_raw",seg["vo"]+".mp3"),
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
# tick clicks at counter beats: seg1 (-1.0), seg5 (-1.5), seg8 (-2.0), seg11 (minus two)
for at in [timeline[0]["start"]+0.1, timeline[4]["start"]+1.4, timeline[7]["start"]+1.6,
           timeline[10]["start"]+1.4]:
    n = int(0.03*SR); click = rng.standard_normal(n)*np.exp(-np.arange(n)/(0.004*SR))
    add(at, click, 0.10)
# door knocks seg10: two knocks, then three answering knocks (deeper)
def knock(at, gain, f0):
    n = int(0.28*SR); t = np.arange(n)/SR
    th = np.sin(2*np.pi*(f0+60*np.exp(-t*30))*t)*np.exp(-t*18)
    th += 0.5*rng.standard_normal(n)*np.exp(-t*60)
    add(at, th, gain)
k0 = timeline[9]["start"]+0.5
knock(k0, 0.42, 95); knock(k0+0.45, 0.42, 95)
k1 = timeline[9]["start"]+2.0
knock(k1, 0.5, 62); knock(k1+0.42, 0.5, 62); knock(k1+0.84, 0.55, 58)
# heartbeat alley/door segments
for at in [timeline[7]["start"]+1.0, timeline[7]["start"]+2.0, timeline[8]["start"]+0.8,
           timeline[8]["start"]+1.8, timeline[10]["start"]+0.6, timeline[10]["start"]+1.6]:
    n = int(0.22*SR); th = np.sin(2*np.pi*52*np.arange(n)/SR)*np.exp(-np.arange(n)/(0.06*SR))
    add(at, th, 0.30)

mix = np.clip(mix*0.6, -0.98, 0.98)
stereo = np.stack([mix, mix], axis=1)
with wave.open(os.path.join(BASE,"mix_raw.wav"),"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((stereo*32767).astype(np.int16).tobytes())
print("mix_raw written", total)
