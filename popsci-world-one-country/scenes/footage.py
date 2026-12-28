"""Archive video clip as a shot (projects/*/footage/<name>.*). Fills the frame by cropping, never stretching.

params: clip name, start (seconds into the source), speed (default 1), zoom (extra crop, default 1.0)
"""
import subprocess
import numpy as np
import moderngl
from engine.core import ROOT, FULLSCREEN_VS

FS = """
#version 410
in vec2 uv; out vec4 o; uniform sampler2D img; uniform float gain;
void main(){ vec3 c=pow(texture(img,vec2(uv.x,1.-uv.y)).rgb,vec3(1.7)); o=vec4(c*gain,1.); }
"""


class Scene:
    def __init__(self, r):
        self.r = r
        self.prog = r.program(FULLSCREEN_VS, FS)
        self.tex = r.ctx.texture((r.w, r.h), 3)
        self.key, self.proc, self.n, self.last = None, None, -1, None

    def open(self, p):
        path = next((ROOT / "projects").glob(f"*/footage/{p['clip']}.*"))
        z = p.get("zoom", 1.0)
        W, H = int(self.r.w * z) // 2 * 2, int(self.r.h * z) // 2 * 2
        vf = (f"setpts=(PTS-STARTPTS)/{p.get('speed', 1.0)},fps=30,"
              f"scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={self.r.w}:{self.r.h}")
        if self.proc:
            self.proc.kill()
        self.proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(p.get("start", 0)), "-stream_loop", "-1",
                                      "-i", str(path), "-vf", vf, "-an", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                     stdout=subprocess.PIPE)
        self.n, self.last = -1, None

    def render(self, t, p, dur):
        want = max(int(round(t * 30)), 0)
        key = (p["clip"], p.get("start", 0))
        if key != self.key or want < self.n:
            self.key = key
            self.open(p)
        size = self.r.w * self.r.h * 3
        while self.n < want:
            buf = self.proc.stdout.read(size)
            if len(buf) < size:
                break
            self.last, self.n = buf, self.n + 1
        self.tex.write(self.last if self.last else bytes(size))
        self.tex.use(0)
        self.prog["img"] = 0
        self.prog["gain"] = float(p.get("gain", 0.85))
        self.r.scene_fbo.use()
        self.r.ctx.disable(moderngl.BLEND | moderngl.DEPTH_TEST)
        self.r.fullscreen(self.prog)
        return 0.0
