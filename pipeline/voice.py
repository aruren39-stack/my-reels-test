"""声の設定を1か所で決める（声のエンジン・表記）。
settings.json か script.json の voice に書く。
  VOICEVOX:           {"speaker": 8, "name": "春日部つむぎ", "speed": 1.12}
  Style-Bert-VITS2:   {"engine": "sbv2", "model": "jvnv-M2-jp", "name": "jvnv-M2-jp", "style": "Neutral", "speed": 1.0}
"""


def resolve(cfg, sp):
    """チャンネルの設定に、動画ごとの設定を重ねる。声のエンジンが違うときは混ぜない"""
    base, own = cfg["voice"], sp.get("voice", {})
    engine = own.get("engine") or ("sbv2" if "model" in own else "voicevox" if "speaker" in own else base.get("engine", "voicevox"))
    v = {**(base if base.get("engine", "voicevox") == engine else {"speed": 1.0}), **own, "engine": engine}
    if engine == "voicevox" and "speaker" not in v:
        raise SystemExit("VOICEVOX の話者番号（voice.speaker）がありません")
    if engine == "sbv2" and "model" not in v:
        raise SystemExit("Style-Bert-VITS2 のモデル名（voice.model）がありません")
    if engine not in ("voicevox", "sbv2"):
        raise SystemExit(f"知らない声のエンジンです: {engine}")
    return v


def credit(v, full=False):
    """動画の中の表記（短い）と、投稿文の表記（full=True。ライセンスつき）"""
    if v["engine"] == "voicevox":
        return f"VOICEVOX:{v['name']}"
    short = f"Style-Bert-VITS2 {v['name']}"
    return short + "（JVNVコーパスで学習したモデル / CC BY-SA 4.0）" if full else short


if __name__ == "__main__":  # usage: python3 pipeline/voice.py <script.json> [engine か model]
    import json, os, sys
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
    v = resolve(json.load(open(os.path.join(root, "settings.json"), encoding="utf-8")), json.load(open(sys.argv[1], encoding="utf-8")))
    print(v.get(sys.argv[2] if len(sys.argv) > 2 else "engine", ""))
