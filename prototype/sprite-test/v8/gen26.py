import base64, json, subprocess, concurrent.futures as cf
P = """Draw ONE tiny pixel-art game sprite of this character (references: model sheet, face close-up, a bigger pixel version, and my tiny pixel draft for size/layout).
SIZE: the whole character is only about 28 pixels tall and 22 pixels wide on a strict pixel grid (like Sephiria or other small-sprite action roguelites), upscaled with nearest-neighbour so every pixel is a perfectly square, equal-sized, crisp block (about 32x32 screen pixels per sprite pixel).
STYLE: iconic, readable at tiny size: keep only the key features, exaggerated. 1px dark outline, limited palette (about 16 colors), NO anti-aliasing, NO blur, NO gradients.
PROPORTIONS: super-deformed chibi, head + big cap is half of the height.
KEY FEATURES: big white captain cap with black visor and a gold emblem; black ribbons with small tags on both sides of the cap; long straight mint hair (#90E2E0) with blunt bangs; face front-facing with two eyes (blue with pink center), tiny blush; black top with mint accents; white puffy sleeves; white leotard; white boots with teal soles; small white cape; holds an axe in her right-side hand, axe head near the ground: white handle, silver head with a pink edge.
Plain flat light-grey background, sprite centred, nothing else, no text."""
REFS=["sheet.png","face.png","v6ref.png","v7ref.png"]
def run(i):
    cmd=["curl","-sS","https://api.openai.com/v1/images/edits","-F",f"model={i}"]
    for r in REFS: cmd+=["-F",f"image[]=@{r};type=image/png"]
    cmd+=["--form-string",f"prompt={P}","-F","size=1024x1024","-F","quality=high","-F","n=1"]
    out=subprocess.run(cmd,capture_output=True,text=True,timeout=600)
    try: d=json.loads(out.stdout)
    except Exception: return i,(out.stdout+out.stderr)[:500]
    if "data" not in d: return i,json.dumps(d)[:600]
    open(f"{i}.png","wb").write(base64.b64decode(d["data"][0]["b64_json"])); return i,"ok"
with cf.ThreadPoolExecutor() as ex:
    for r in ex.map(run,["gpt-image-2.6-flare","gpt-image-2.6-sunburst"]): print(*r)
