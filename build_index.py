import json, html, os
BASE=os.path.dirname(os.path.abspath(__file__))
TL=json.load(open(os.path.join(BASE,"timeline.json")))
SEGS,TOTAL,GAP=TL["segments"],TL["total"],TL["gap"]
bounds=[0.0]+[s["start"]-GAP/2 for s in SEGS[1:]]+[TOTAL]
# counter beats: (seg_index, offset, duration, label)
beats=[(0,0.0,4.5,"LAG -1.0s"),(5,0.6,3.2,"LAG -1.5s"),(20,0.8,3.4,"LAG -2.0s"),(22,1.0,5.2,"LAG -2.0s")]
rule_seg=11
end_start=SEGS[23]["end"]+0.3
follow_start=SEGS[24]["start"]

css="""*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;overflow:hidden;background:#000;font-family:"DejaVu Sans",Arial,sans-serif}
#root{position:relative;width:1080px;height:1920px;overflow:hidden;background:#000}
.clip{position:absolute}
.scene{inset:0;width:1080px;height:1920px;overflow:hidden;background:#000}
.scene img{width:100%;height:100%;object-fit:cover;display:block;will-change:transform}
#vignette{inset:0;z-index:40;pointer-events:none;background:radial-gradient(ellipse at 50% 46%,rgba(0,0,0,0) 52%,rgba(0,0,0,.55) 100%)}
#grain{inset:-40px;z-index:41;pointer-events:none;opacity:.08;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='240' height='240'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='240' height='240' filter='url(%23n)'/%3E%3C/svg%3E")}
#watermark{top:54px;left:44px;z-index:60;color:#fff;font-size:38px;font-weight:800;letter-spacing:.28em;text-shadow:0 2px 10px #000,0 0 3px #000}
.counter{top:108px;right:44px;z-index:60;color:#ff2a2a;font-size:64px;font-weight:800;letter-spacing:.04em;text-shadow:0 3px 12px #000,0 0 4px #000;font-variant-numeric:tabular-nums}
.sub{top:196px;left:60px;right:60px;z-index:61;text-align:center;color:#fff;font-size:63px;font-weight:800;line-height:1.28;text-shadow:3px 3px 0 #000,-3px 3px 0 #000,3px -3px 0 #000,-3px -3px 0 #000,0 6px 22px rgba(0,0,0,.9)}
#rulecard{left:80px;right:80px;top:1240px;z-index:62;background:rgba(0,0,0,.82);border:4px solid #ff2a2a;padding:52px 44px;text-align:center;opacity:0}
#rulecard .r1{color:#ff2a2a;font-size:56px;font-weight:800;letter-spacing:.34em;margin-bottom:22px}
#rulecard .r2{color:#fff;font-size:68px;font-weight:800;line-height:1.25}
#myturn{left:0;right:0;top:1180px;z-index:62;text-align:center;color:#ff2a2a;font-size:150px;font-weight:800;letter-spacing:.14em;text-shadow:0 0 26px rgba(255,0,0,.55),4px 4px 0 #000;opacity:0;transform:scaleX(-1)}
#endcard{inset:0;z-index:63;background:rgba(0,0,0,.62);display:flex;flex-direction:column;align-items:center;justify-content:center;opacity:0;text-align:center}
#endcard .ep{color:#ff2a2a;font-size:52px;font-weight:800;letter-spacing:.42em;margin-bottom:34px}
#endtitle{color:#fff;font-size:104px;font-weight:800;line-height:1.12;text-shadow:0 6px 30px #000}
#endcard .brand{color:#ff2a2a;font-size:46px;font-weight:800;letter-spacing:.5em;margin-top:52px}
#hook{left:56px;right:56px;top:1470px;z-index:64;background:rgba(0,0,0,.78);border-left:14px solid #ff2a2a;padding:34px 40px;text-align:center;opacity:0}
#hook .h1{color:#fff;font-size:88px;font-weight:800;line-height:1.08;letter-spacing:.02em;text-shadow:0 4px 18px #000}
#hook .h1 span{color:#ff2a2a}
#endcard .follow{margin-top:64px;background:#ff2a2a;color:#fff;font-size:64px;font-weight:800;letter-spacing:.08em;padding:28px 52px;border-radius:999px;text-shadow:0 2px 8px rgba(0,0,0,.45);box-shadow:0 10px 36px rgba(255,42,42,.45);opacity:0}
#endcard .daily{color:#fff;font-size:42px;font-weight:800;letter-spacing:.30em;margin-top:38px;text-shadow:0 3px 14px #000;opacity:0}
#dip{inset:0;z-index:50;background:#000;opacity:0;pointer-events:none}
#flash{inset:0;z-index:51;background:#7a0000;opacity:0;pointer-events:none}"""

out=[]
out.append(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width=1080, height=1920"/>
<script src="gsap.min.js"></script>
<style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL:.3f}" data-width="1080" data-height="1920" data-fps="30">""")
for i,s in enumerate(SEGS):
    out.append(f'<div id="scene{i}" class="clip scene" data-start="{bounds[i]:.3f}" data-duration="{bounds[i+1]-bounds[i]:.3f}" data-track-index="0" style="z-index:{10+i}"><img src="assets/{s["img"]}.jpg" alt=""/></div>')
out.append(f'<div id="vignette" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="1"></div>')
out.append(f'<div id="grain" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="1"></div>')
out.append(f'<div id="dip" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="2"></div>')
out.append(f'<div id="flash" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="2"></div>')
out.append(f'<div id="watermark" class="clip" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="4">AETHERISZK</div>')
for j,(i,off,d,label) in enumerate(beats):
    out.append(f'<div id="cnt{j}" class="clip counter" data-start="{SEGS[i]["start"]+off:.3f}" data-duration="{d:.3f}" data-track-index="4">{label}</div>')
word_times=[]
for i,s in enumerate(SEGS):
    words=s["text"].split(); weights=[len(w)+2 for w in words]; tot=sum(weights)
    t=s["start"]; spans=[]
    for k,(w,wt) in enumerate(zip(words,weights)):
        spans.append(f'<span id="w{i}_{k}">{html.escape(w)}</span>')
        word_times.append((f"#w{i}_{k}",round(t,3)))
        t+=s["dur"]*wt/tot
    out.append(f'<div id="sub{i}" class="clip sub" data-start="{s["start"]:.3f}" data-duration="{s["dur"]+0.35:.3f}" data-track-index="3">{" ".join(spans)}</div>')
rs=SEGS[rule_seg]
out.append(f'<div id="rulecard" class="clip" data-start="{rs["start"]+0.4:.3f}" data-duration="{rs["dur"]+0.5:.3f}" data-track-index="5"><div class="r1">RULE 3</div><div class="r2">Never follow a movement you did not start.</div></div>')
mt=SEGS[20]
out.append(f'<div id="myturn" class="clip" data-start="{mt["start"]+2.3:.3f}" data-duration="{mt["dur"]+1.2:.3f}" data-track-index="5">MINUS TWO</div>')
out.append(f'<div id="hook" class="clip" data-start="0" data-duration="2.600" data-track-index="6"><div class="h1">HE MOVES<br/><span>BEFORE ME</span></div></div>')
out.append(f'<div id="endcard" class="clip" data-start="{end_start:.3f}" data-duration="{TOTAL-end_start:.3f}" data-track-index="6"><div class="ep">EPISODE 3</div><div id="endtitle">THE COVERED<br/>MIRROR</div><div class="follow" id="followcta">FOLLOW FOR EPISODE 3</div><div class="daily" id="dailyline">AETHERISZK — NEW EPISODE EVERY DAY</div></div>')
out.append(f'<audio id="mix" src="mix.wav" data-start="0" data-duration="{TOTAL:.3f}" data-track-index="7" data-volume="1"></audio>')
out.append('</div><script>')
out.append('window.__timelines = window.__timelines || {};')
out.append('const tl = gsap.timeline({paused:true});')
pans=[(1.08,0,0,1.18,-18,-24),(1.16,16,-10,1.07,0,10),(1.07,-14,8,1.17,14,-18),(1.18,0,-22,1.08,0,0)]
for i in range(len(SEGS)):
    a=pans[i%4]; d=bounds[i+1]-bounds[i]
    out.append(f'tl.fromTo("#scene{i} img",{{scale:{a[0]},x:{a[1]},y:{a[2]}}},{{scale:{a[3]},x:{a[4]},y:{a[5]},duration:{d:.3f},ease:"none"}},{bounds[i]:.3f});')
    if i>0:
        out.append(f'tl.fromTo("#scene{i}",{{opacity:0}},{{opacity:1,duration:0.45,ease:"power2.inOut"}},{bounds[i]:.3f});')
for sel,t in word_times:
    out.append(f'tl.set("{sel}",{{color:"#ff2a2a"}},{t:.3f});')
for j,(i,off,d,label) in enumerate(beats):
    out.append(f'tl.fromTo("#cnt{j}",{{opacity:0,scale:1.25}},{{opacity:1,scale:1,duration:0.18,ease:"power3.out"}},{SEGS[i]["start"]+off:.3f});')
import random
rng=random.Random(7); t=0.0
while t<TOTAL:
    out.append(f'tl.set("#grain",{{x:{rng.randint(-11,11)},y:{rng.randint(-9,9)}}},{t:.2f});'); t+=0.5
out.append(f'tl.fromTo("#rulecard",{{opacity:0,scale:0.92}},{{opacity:1,scale:1,duration:0.4,ease:"power3.out"}},{rs["start"]+0.4:.3f});')
out.append(f'tl.to("#rulecard",{{opacity:0,duration:0.35,ease:"power2.in"}},{rs["end"]+0.55:.3f});')
out.append(f'tl.fromTo("#myturn",{{opacity:0}},{{opacity:0.92,duration:0.5,ease:"power2.out"}},{mt["start"]+2.3:.3f});')
out.append(f'tl.to("#myturn",{{opacity:0,duration:0.4,ease:"power2.in"}},{mt["end"]+1.1:.3f});')
out.append(f'tl.fromTo("#endcard",{{opacity:0}},{{opacity:1,duration:0.7,ease:"power2.out"}},{end_start:.3f});')
out.append(f'tl.fromTo("#endtitle",{{scale:0.94}},{{scale:1.02,duration:3.4,ease:"power2.out"}},{end_start:.3f});')
dip_t=SEGS[20]["start"]+2.2
out.append(f'tl.fromTo("#dip",{{opacity:0}},{{opacity:0.85,duration:0.22,ease:"power2.in"}},{dip_t:.3f});')
out.append(f'tl.to("#dip",{{opacity:0,duration:0.5,ease:"power2.out"}},{dip_t+0.28:.3f});')
flash_t=SEGS[22]["start"]+1.2
out.append(f'tl.fromTo("#flash",{{opacity:0}},{{opacity:0.55,duration:0.08}},{flash_t:.3f});')
out.append(f'tl.to("#flash",{{opacity:0,duration:0.45,ease:"power2.out"}},{flash_t+0.08:.3f});')
out.append('tl.fromTo("#hook",{opacity:0,y:44,scale:0.96},{opacity:1,y:0,scale:1,duration:0.38,ease:"power3.out"},0.05);')
out.append('tl.to("#hook",{opacity:0,y:-24,duration:0.35,ease:"power2.in"},2.25);')
out.append(f'tl.fromTo("#followcta",{{opacity:0,scale:0.88}},{{opacity:1,scale:1,duration:0.45,ease:"back.out(1.8)"}},{follow_start:.3f});')
out.append(f'tl.fromTo("#dailyline",{{opacity:0,y:18}},{{opacity:1,y:0,duration:0.5,ease:"power2.out"}},{follow_start+0.35:.3f});')
out.append(f'tl.to("#followcta",{{scale:1.06,duration:0.55,ease:"sine.inOut",yoyo:true,repeat:3}},{follow_start+0.55:.3f});')
out.append('tl.fromTo("#watermark",{opacity:0},{opacity:0.92,duration:0.8},0.1);')
out.append('window.__timelines["main"] = tl;')
out.append('tl.seek(0);')
out.append('</script></body></html>')
open(os.path.join(BASE,"index.html"),"w").write("\n".join(out)+"\n")
print("index.html written, total",TOTAL)
