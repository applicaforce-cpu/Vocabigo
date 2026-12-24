"""Kokoro-82M seslendirme.
  02_tts.py check-test   riskli cumleler icin plain/fixed A/B (tam bolum uretmez)
  02_tts.py phonemes     sozlukteki kelimelerin varsayilan ve gecersiz kilinmis fonemleri
  02_tts.py episode      tum bolum (yalnizca config'te pronunciation_approved=true iken)"""
import json, shutil, subprocess, sys
import numpy as np
import soundfile as sf
from textlib import EP, apply_map, config, leftovers, normalize, sentences, tts_text

SR = 24000
cfg = config()

def pipeline():
    from kokoro import KPipeline
    return KPipeline(lang_code=cfg["lang_code"], repo_id="hexgrad/Kokoro-82M")

def speak(pipe, text):
    return np.concatenate([np.asarray(r.audio) for r in pipe(text, voice=cfg["voice"], speed=cfg["speed"])])

def check_test():
    out = EP / "audio/voice_tests/pronunciation_check"
    out.mkdir(parents=True, exist_ok=True)
    pipe, joined, manifest = pipeline(), [], []
    for i, display in enumerate(cfg["test_sentences"], 1):
        item = {"id": f"t{i:02d}", "display_text": display, "tts_text": tts_text(display, cfg),
                "unconverted": leftovers(normalize(display, cfg))}
        for kind, text in (("plain", display), ("fixed", item["tts_text"])):
            audio = speak(pipe, text)
            sf.write(out / f"{item['id']}_{kind}.wav", audio, SR)
            if kind == "fixed":
                joined += [audio, np.zeros(int(SR * 0.6), dtype=np.float32)]
        manifest.append(item)
        print(item["id"], "ok")
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    sf.write(out / "all.wav", np.concatenate(joined), SR)
    subprocess.run([shutil.which("ffmpeg"), "-loglevel", "error", "-y", "-i", str(out / "all.wav"), "-af",
                    "loudnorm=I=-16:TP=-1.5", "-ar", "48000", "-b:a", "192k", str(out / "all_hard_words_check.mp3")], check=True)
    (out / "all.wav").unlink()

def phonemes():
    pipe = pipeline()
    ph = lambda t: pipe.g2p(t)[0]
    for word, rule in cfg["pronunciation_map"].items():
        print(f"{word} | {ph(word)} | {ph(apply_map(word, cfg))}")

def episode():
    if not cfg.get("pronunciation_approved"):
        sys.exit("Onay yok: once kisa testi dinleyip onaylayin (pronunciation_approved).")
    out = EP / "audio/episode"
    out.mkdir(parents=True, exist_ok=True)
    pipe, manifest = pipeline(), []
    for i, (section, display) in enumerate(sentences(), 1):
        item = {"id": f"e{i:03d}", "section": section, "display_text": display, "tts_text": tts_text(display, cfg)}
        sf.write(out / f"{item['id']}_fixed.wav", speak(pipe, item["tts_text"]), SR)
        manifest.append(item)
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

{"check-test": check_test, "phonemes": phonemes, "episode": episode}[sys.argv[1]]()
