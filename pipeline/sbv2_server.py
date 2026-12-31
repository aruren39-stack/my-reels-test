"""Style-Bert-VITS2 で日本語を読み上げる、手元だけのサーバー（127.0.0.1）。pipeline/sbv2_start.sh が起動する。

POST /synth {"text", "style", "style_weight", "speed", "seed"} → {"wav": base64, "duration": 秒, "times": [文字ごとの読み始めの秒], "kana": 読み}
"""
import base64, io, json, os, sys, wave
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import torch
from huggingface_hub import HfApi, snapshot_download
from style_bert_vits2.constants import Languages
from style_bert_vits2.nlp import bert_models, clean_text
from style_bert_vits2.tts_model import TTSModel

MODEL = os.environ.get("SBV2_MODEL", "jvnv-M2-jp")
REPO, REV = "litagin/style_bert_vits2_jvnv", "205830ca1d49e666ddfbf2a755f0108e9cade4dd"
BERT, BERT_REV = "ku-nlp/deberta-v2-large-japanese-char-wwm", "547b0e8b044fba3f9b84d0ab9f990440bd130c8b"
PORT = int(os.environ.get("SBV2_PORT", "50022"))


def card(repo, rev):
    """使う版とライセンスを、記録として出す"""
    i = HfApi().model_info(repo, revision=rev)
    print(f"model: {repo} revision={i.sha} license={getattr(i.card_data, 'license', None)}", flush=True)
    return i.sha


rev, bert_rev = card(REPO, REV), card(BERT, BERT_REV)
root = Path(snapshot_download(REPO, revision=rev, allow_patterns=[f"{MODEL}/*"])) / MODEL
weights = sorted(root.glob("*.safetensors"))
if not weights:
    sys.exit(f"モデル {MODEL} が {REPO} にありません")
bert = snapshot_download(BERT, revision=bert_rev, ignore_patterns=["*.msgpack", "*.h5"])
bert_models.load_model(Languages.JP, bert)
bert_models.load_tokenizer(Languages.JP, bert)
model = TTSModel(weights[-1], root / "config.json", root / "style_vectors.npy", "cpu")
model.load()
print(f"weights: {weights[-1].name} / styles: {list(model.style2id)}", flush=True)

net, last = model._TTSModel__net_g, {}
_infer = net.infer


def infer(*a, **k):  # 音の長さ（どの音を何フレーム読んだか）を控えておく
    r = _infer(*a, **k)
    last["frames"] = r[1].squeeze().sum(0).cpu().numpy()
    return r


net.infer = infer


SAY = {"%": "パーセント", "％": "パーセント", "℃": "度", "+": "プラス", "＋": "プラス", "&": "アンド", "＆": "アンド", "=": "イコール", "＝": "イコール"}


def spoken(text):
    """そのままだと読み飛ばされる記号を、言葉に直す（例: 3% → 3パーセント）"""
    return "".join(SAY.get(c, c) for c in text)


def phones(text):
    text = spoken(text)
    try:
        return clean_text(text, Languages.JP, use_jp_extra=True, raise_yomi_error=False)[1][1:-1] if text.strip("、。？！「」 ") else []
    except Exception:  # 言葉の途中で切れて読めないとき
        return None


def synth(q):
    text = q["text"]
    torch.manual_seed(int(q.get("seed", 0))); np.random.seed(int(q.get("seed", 0)))
    sr, audio = model.infer(spoken(text), language=Languages.JP, length=1 / float(q.get("speed", 1)), line_split=False,
                            style=q.get("style", "Neutral"), style_weight=float(q.get("style_weight", 1)))
    dur = len(audio) / sr
    cum = np.concatenate([[0], np.cumsum(last["frames"])]); cum = cum / cum[-1] * dur
    times, prev = [], 0.0
    for i in range(len(text)):  # i 文字目の手前までの音の数から、読み始めの時刻を出す
        p = phones(text[:i])
        if p is not None:
            prev = max(prev, float(cum[min(2 * len(p) + 2, len(cum) - 1)]))
        times.append(round(prev, 3))
    b = io.BytesIO()
    with wave.open(b, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.asarray(audio, dtype=np.int16).tobytes())
    return {"wav": base64.b64encode(b.getvalue()).decode(), "duration": dur, "times": times, "phones": " ".join(phones(text) or [])}


class H(BaseHTTPRequestHandler):
    def reply(self, code, obj):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        self.reply(200, {"model": MODEL, "styles": list(model.style2id)})

    def do_POST(self):
        try:
            self.reply(200, synth(json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
        except Exception as e:
            self.reply(500, {"error": f"{type(e).__name__}: {e}"})

    def log_message(self, *a):
        pass


print("ready", flush=True)
HTTPServer(("127.0.0.1", PORT), H).serve_forever()
