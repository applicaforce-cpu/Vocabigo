"""Test 1 - gercek perspektifli 3B kamera: zemin duzlemi, astronot, Dunya, yildizlar ayri katman."""
from common import *

DUR = duration("astronaut", 8)
OFF = duration("hook", 4.6) - 1.25      # kancada gecen sure: hareket oradan devam eder


class Scene:
    def __init__(self):
        img, dep, pt, k = load("02_astronaut", (96, 0))
        self.img, self.k = img, k
        self.hy = pt(0, 548)[1]                       # ufuk
        self.feet = pt(861, 679)
        self.ec, self.er = pt(903, 228), 168 * k

        # astronot dis hatti: 5x buyutmede elle cizildi (GrabCut botlari kaybediyordu)
        outline = [(300, 130), (312, 105), (385, 88), (420, 58), (465, 50), (520, 75), (545, 95), (640, 115), (685, 145),
                   (697, 215), (695, 300), (715, 385), (755, 450), (790, 560), (822, 660), (842, 720), (832, 790), (820, 830),
                   (822, 885), (790, 925), (770, 920), (775, 850), (735, 825), (700, 830), (692, 870), (712, 950), (702, 1000),
                   (685, 990), (680, 930), (660, 960), (662, 1040), (640, 1130), (625, 1200), (635, 1300), (640, 1420),
                   (690, 1470), (698, 1560), (690, 1580), (640, 1595), (560, 1590), (535, 1540), (530, 1430), (535, 1340),
                   (505, 1180), (478, 1060), (465, 1000), (450, 1000), (432, 1060), (412, 1180), (385, 1330), (378, 1430),
                   (375, 1560), (340, 1592), (260, 1590), (228, 1560), (228, 1450), (240, 1420), (232, 1320), (245, 1190),
                   (240, 1090), (250, 990), (255, 900), (232, 840), (200, 830), (165, 850), (160, 920), (130, 920),
                   (95, 860), (95, 825), (105, 810), (80, 750), (82, 690), (115, 620), (145, 540), (170, 455), (225, 385),
                   (232, 300), (240, 145)]
        am = poly([(770 + x / 5, 360 + y / 5) for x, y in outline], pt, 0)
        self.astro = cv2.GaussianBlur(am, (0, 0), 1.1)
        hole = cv2.dilate((self.astro > 0.1).astype(np.uint8), np.ones((17, 17)))

        # gokyuzu / zemin siniri (ufuk ve tepeler)
        sky = poly([(0, 0), (1720, 0), (1720, 552), (1640, 562), (1500, 505), (1300, 500), (1070, 566), (940, 563),
                    (800, 566), (640, 530), (560, 532), (420, 566), (300, 545), (220, 492), (90, 520), (0, 508)], pt, 1.2)
        self.ground_a = 1 - sky

        # astronotun arkasini doldur
        plate = cv2.inpaint((img * 255).astype(np.uint8), hole, 9, cv2.INPAINT_TELEA).astype(np.float32) / 255
        soft = cv2.GaussianBlur(cv2.dilate(hole, np.ones((9, 9))).astype(np.float32), (0, 0), 4)
        tight = cv2.dilate((self.astro > 0.1).astype(np.uint8), np.ones((7, 7)))
        tight[int(self.feet[1]) - 3:] = 0             # botlarin altindaki golge oldugu gibi kalir
        self.ground = cv2.inpaint((img * 255).astype(np.uint8), tight, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255

        # Dunya'siz gokyuzu: saginda kalan yildizli bolgeden yama
        yy, xx = YY, XX
        rr = np.hypot(xx - self.ec[0], yy - self.ec[1])
        patch = remap(plate, xx + 470, yy + 6)
        above = remap(plate, xx - 520, yy - 90)    # tepelerin ustunden temiz yildiz yamasi
        patch = np.where((xx + 470 >= W)[..., None], remap(plate, xx - 520, yy), patch)
        self.sky = mix(plate, patch, 1 - smooth(self.er + 14, self.er + 60, rr))
        self.sky = mix(self.sky, above, np.clip(soft * 1.6, 0, 1))
        self.earth_a = (1 - smooth(self.er - 1.5, self.er + 1.5, rr))
        self.halo = np.exp(-np.maximum(rr - self.er, 0) / 14) * (rr >= self.er - 1) * smooth(-60, 120, self.ec[0] - xx)

        self.s1, self.p1 = starfield(3, 1400)
        self.s2, self.p2 = starfield(7, 260)
        clouds = cv2.imread(str(ROOT / "assets/earth_clouds_1024.png"), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        self.clouds = clouds[..., 3] if clouds.shape[2] == 4 else clouds[..., 0]

    def frame(self, t, raw=False):
        t = t if raw else t + OFF
        u = smooth(-0.6, DUR + OFF + 0.6, t)
        cx = W / 2
        dz = 0.00078 * u                              # ileri kamera yolu (zemin duzlemi)
        truck = (u - 0.5) * 0.20                      # yana kayma

        # gokyuzu: cok uzak, hafif donus + yaklasma
        M = cv2.getRotationMatrix2D((cx, 300), (u - 0.5) * 1.6, 1.05 + 0.02 * u)
        M[0, 2] += (u - 0.5) * -14
        c = cv2.warpAffine(self.sky, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        for s, p, g, sp in ((self.s1, self.p1, 0.55, 2.3), (self.s2, self.p2, 0.9, 3.7)):
            tw = s * (0.65 + 0.35 * np.sin(t * sp + p))
            c = c + cv2.warpAffine(tw * g, M, (W, H))[..., None] * np.array([1.0, 0.95, 0.9], np.float32)

        # Dunya: uzak cisim, az parallax; bulutlar kure uzerinde bagimsiz doner
        es = 1.0 + 0.09 * u
        ex, ey = self.ec[0] - (u - 0.5) * 46, self.ec[1] - 6 * u
        lx, ly = (XX - ex) / es, (YY - ey) / es
        mx, my = self.ec[0] + lx, self.ec[1] + ly
        a = remap(self.earth_a, mx, my, cv2.BORDER_CONSTANT)
        e = remap(self.img, mx, my)
        nx, ny = lx / self.er, ly / self.er
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        lon = np.arctan2(nx, nz) / (2 * np.pi) + 0.5 + t * 0.012
        lat = 0.5 + np.arcsin(np.clip(ny, -1, 1)) / np.pi
        cl = remap(self.clouds, (lon % 1) * (self.clouds.shape[1] - 1), lat * (self.clouds.shape[0] - 1), cv2.BORDER_WRAP)
        lit = 0.10 + 0.55 * smooth(-0.1, -0.95, nx)   # isik soldan
        e = mix(e, np.array([1.0, 0.93, 0.86], np.float32) * lit[..., None], cl * 0.55 * smooth(0.02, 0.35, nz))
        c = mix(c, e, a)
        c += remap(self.halo, mx, my, cv2.BORDER_CONSTANT)[..., None] * np.array([0.34, 0.22, 0.10], np.float32)

        # zemin: ufkun altinda satir derinligine gore gercek perspektif
        below = np.maximum(YY - self.hy, 0)
        den = 1 + dz * below + 0.018 * u
        gx = cx + (XX - cx) / den + truck * below / den + (u - 0.5) * 16
        gy = self.hy + (YY - self.hy) / den
        gm = remap(self.ground_a, gx, gy, cv2.BORDER_REPLICATE)
        g = remap(self.ground, gx, gy)
        c = mix(c, g, gm)

        # astronot: ayaklari zemindeki noktaya kilitli
        fx, fy = self.feet
        b = fy - self.hy                              # kaynakta ufuk altindaki mesafe
        d = 1 + 0.018 * u
        nb = b * d / (1 - dz * b) if dz * b < 0.9 else b
        s = nb / b
        nfy = self.hy + nb
        nfx = cx + (fx - cx - (u - 0.5) * 16 - truck * b) * s + 0
        mx, my = fx + (XX - nfx) / s, fy + (YY - nfy) / s
        am = remap(self.astro, mx, my, cv2.BORDER_CONSTANT)
        c = mix(c, remap(self.img, mx, my), am)

        # gunes parlamasi
        r = np.hypot(XX - (60 + 90 * u), YY - (95 + 8 * u))
        fl = np.exp(-r / 190) * (0.10 + 0.03 * np.sin(t * 1.3))
        c += fl[..., None] * np.array([0.8, 0.9, 1.0], np.float32)
        return c
