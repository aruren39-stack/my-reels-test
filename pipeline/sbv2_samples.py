"""Style-Bert-VITS2 の試し聞き。 usage: python3 pipeline/sbv2_samples.py <出力フォルダ>（先に pipeline/sbv2_start.sh）"""
import base64, json, os, subprocess, sys, urllib.request

URL = f"http://127.0.0.1:{os.environ.get('SBV2_PORT', '50022')}/"
TEXT = ["AIは、なぜ自信満々にまちがえるんだろう？",
        "2025年に公開された論文の例です。AIに、ある研究者の誕生日を三回聞きました。",
        "まぐれでも、当たれば1点。高い点をめざして作られるAIは、分からなくても答えやすくなるんです。"]
op = urllib.request.build_opener(urllib.request.ProxyHandler({}))
styles = json.loads(op.open(URL).read())["styles"]
print("スタイル:", ", ".join(styles))
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
r = json.loads(op.open(urllib.request.Request(URL + "synth", data=json.dumps({"text": "24種類で3%。6種類では、30%。"}).encode()), timeout=300).read())
assert r["phones"].count("p a a s e N t o") == 2, "「%」が読まれていません: " + r["phones"]
plans = [("1-neutral", "Neutral", 1, 1.0), ("2-neutral-fast", "Neutral", 1, 1.15)] + [("3-happy", "Happy", 1, 1.0)] * ("Happy" in styles)
for name, style, weight, speed in plans:
    files = []
    for i, t in enumerate(TEXT):
        body = json.dumps({"text": t, "style": style, "style_weight": weight, "speed": speed}).encode()
        r = json.loads(op.open(urllib.request.Request(URL + "synth", data=body), timeout=300).read())
        assert len(r["times"]) == len(t) and r["times"] == sorted(r["times"]) and r["times"][-1] <= r["duration"], "読み始めの時刻がおかしい"
        f = f"{out}/{name}-{i}.wav"; open(f, "wb").write(base64.b64decode(r["wav"])); files.append(f)
        print(f"{name}: {r['duration']:.2f}秒 {len(t) / r['duration']:.1f}文字/秒  {r['phones']}")
    ins = [x for f in files for x in ("-i", f)]
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", "".join(f"[{i}:a]apad=pad_dur=0.35[a{i}];" for i in range(len(files))) + "".join(f"[a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[o]", "-map", "[o]", "-ar", "44100", "-b:a", "160k", f"{out}/{name}.mp3"], check=True)
    for f in files:
        os.remove(f)
