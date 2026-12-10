# 몬스터 스프라이트 시트를 GPT 이미지 모델로 그리기(두 모델 시안 → raw/ 에 저장, 고른 것을 src/<종류>.png 로 옮겨 mobpix.py)
#   python3 gen.py [--m=flare|sunburst] [종류...]     예) python3 gen.py r g
# style_ref.png: 게임 화면(플레이어+바닥)을 스타일 참고로 같이 보냄
import base64, json, subprocess, sys, concurrent.futures as cf, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('raw', exist_ok=True)

STYLE = """Make a PIXEL-ART SPRITE SHEET of ONE enemy for a 2D side-scrolling action platformer set inside a white-and-teal space warship.
The attached image is an in-game screenshot for STYLE ONLY: match its pixel density, chunky dark outline, colour saturation and cute-but-readable look. The girl in it is the player (about 40 art-pixels tall) - do NOT draw her, and do not draw the floor.

Layout: exactly {n} poses of the SAME creature in ONE horizontal row, left to right, in this order:
{poses}
All poses at the same scale, feet/base on the same invisible ground line, generous empty space between poses (they must not touch or overlap), every pose seen from the SIDE and FACING RIGHT.

Pixel rules: true low-resolution pixel art. One pose is about {h} art-pixels tall;{small} every art pixel is a crisp square block, nearest-neighbour upscaled. Limited palette (about 16-24 colours for the creature), a clean 1-art-pixel near-black outline (#0a0c0e) around the whole silhouette, simple 2-3 step cel shading lit from the top-left, bold readable shapes, bright glowing eyes or lights.
NO anti-aliasing, NO blur, NO soft gradients, NO dithering noise, NO drop shadow, NO floor, NO scenery, NO motion lines, NO text, NO letters, NO numbers, NO frame borders.
Background: fully transparent."""

from specs import MOBS

def prompt(k):
    h, desc, poses = MOBS[k]
    return STYLE.format(n=len(poses), h=h, small=SMALL if h <= 22 else '', poses='\n'.join(f'{i+1}. {p}' for i, p in enumerate(poses))) + '\n\nTHE ENEMY: ' + desc

SMALL = " This is a SMALL enemy, so keep the design VERY SIMPLE: a few big flat shapes, big readable eyes (at least 2x2 art-pixels), thick outline, no tiny details or textures.";
MODELS = ["gpt-image-2.6-flare", "gpt-image-2.6-sunburst"]

def run(job):
    k, model, tag = job
    out_png = f"raw/{k}__{model.split('-')[-1]}{tag}.png"
    if os.path.exists(out_png): return job, "exists"
    cmd = ["curl", "-sS", "https://api.openai.com/v1/images/edits", "-F", f"model={model}",
           "-F", "image[]=@style_ref.png;type=image/png",
           "--form-string", f"prompt={prompt(k)}", "-F", "size=1536x1024", "-F", "quality=high", "-F", "n=1",
           "-F", "background=transparent", "-F", "output_format=png"]
    import time
    for attempt in range(8):
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
        try: d = json.loads(out.stdout)
        except Exception: return job, (out.stdout + out.stderr)[:400]
        if "data" in d: break
        if 'rate_limit' in json.dumps(d): time.sleep(20 + attempt * 10); continue
        return job, json.dumps(d)[:500]
    else: return job, 'rate limited'

    open(out_png, "wb").write(base64.b64decode(d["data"][0]["b64_json"]))
    return job, "ok"

if __name__ == '__main__':
    args = sys.argv[1:]
    models = MODELS
    if args and args[0].startswith('--m='): models = [m for m in MODELS if args[0][4:] in m]; args = args[1:]
    names = args or list(MOBS)
    jobs = [(n, m, '') for n in names for m in models]
    with cf.ThreadPoolExecutor(max_workers=6) as ex:
        for r in ex.map(run, jobs): print(*r, flush=True)
