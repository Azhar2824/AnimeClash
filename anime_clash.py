import pygame
import random
import math
import sys
import time

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

W, H = 480, 854
FPS = 60

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("ANIME CLASH")
clock = pygame.time.Clock()

# ── FONTS ──────────────────────────────────────────────────────
def load_font(size, bold=False):
    for name in ["Yu Gothic", "MS Gothic", "Meiryo", "Arial Unicode MS", "arial"]:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            return f
        except:
            pass
    return pygame.font.Font(None, size)

F_TITLE  = load_font(38, True)
F_BIG    = load_font(28, True)
F_MID    = load_font(20, True)
F_SMALL  = load_font(15, True)
F_TINY   = load_font(12)

# ── COLORS ─────────────────────────────────────────────────────
BG       = (8, 6, 18)
FIELD_T  = (12, 28, 48)   # top (enemy) half
FIELD_B  = (8, 32, 16)    # bottom (player) half
RIVER    = (15, 60, 140)
BRIDGE   = (80, 55, 30)
WHITE    = (255, 255, 255)
BLACK    = (0, 0, 0)
GOLD     = (255, 210, 50)
BLUE     = (60, 140, 255)
RED      = (230, 60, 60)
GREEN    = (50, 210, 90)
GRAY     = (100, 100, 120)
DGRAY    = (30, 30, 45)
PURPLE   = (160, 60, 255)
ORANGE   = (255, 140, 30)
CYAN     = (0, 220, 255)
PINK     = (255, 80, 170)
TEAL     = (0, 200, 180)
INDIGO   = (80, 60, 220)

# ── ANIME CHARACTERS ───────────────────────────────────────────
# Each character has a custom draw function for their avatar
CHARS = [
    {
        "id": "gojo",
        "name": "Годжо",
        "series": "Магическая битва",
        "color": (120, 200, 255),
        "accent": (200, 240, 255),
        "hp": 200, "dmg": 45, "speed": 1.1, "range": 200,
        "cost": 4, "role": "ranged",
        "desc": "Безграничность",
        "power": "Пустота",
        "rarity": "UR",
    },
    {
        "id": "naruto",
        "name": "Наруто",
        "series": "Наруто",
        "color": (255, 160, 30),
        "accent": (255, 220, 100),
        "hp": 260, "dmg": 35, "speed": 1.4, "range": 55,
        "cost": 3, "role": "melee",
        "desc": "Теджуцу тени",
        "power": "Расенган",
        "rarity": "SR",
    },
    {
        "id": "yuji",
        "name": "Юдзи",
        "series": "Магическая битва",
        "color": (220, 80, 80),
        "accent": (255, 160, 160),
        "hp": 300, "dmg": 55, "speed": 1.0, "range": 50,
        "cost": 4, "role": "tank",
        "desc": "Физическое усиление",
        "power": "Дивергентный кулак",
        "rarity": "SR",
    },
    {
        "id": "levi",
        "name": "Леви",
        "series": "Атака Титанов",
        "color": (150, 180, 220),
        "accent": (200, 220, 255),
        "hp": 140, "dmg": 70, "speed": 2.0, "range": 60,
        "cost": 4, "role": "melee",
        "desc": "Лучший солдат",
        "power": "Молниеносный клинок",
        "rarity": "UR",
    },
    {
        "id": "zenitsu",
        "name": "Зеницу",
        "series": "Клинок, рассекающий демонов",
        "color": (255, 230, 50),
        "accent": (255, 200, 30),
        "hp": 130, "dmg": 90, "speed": 2.5, "range": 65,
        "cost": 5, "role": "melee",
        "desc": "Гром и молния",
        "power": "Первая форма: Гром",
        "rarity": "UR",
    },
    {
        "id": "sukuna",
        "name": "Сукуна",
        "series": "Магическая битва",
        "color": (200, 30, 80),
        "accent": (255, 100, 140),
        "hp": 180, "dmg": 80, "speed": 0.9, "range": 180,
        "cost": 5, "role": "ranged",
        "desc": "Король проклятий",
        "power": "Пылающая стрела",
        "rarity": "UR",
    },
    {
        "id": "tanjiro",
        "name": "Тандзиро",
        "series": "Клинок, рассекающий демонов",
        "color": (60, 160, 100),
        "accent": (100, 220, 150),
        "hp": 220, "dmg": 40, "speed": 1.2, "range": 58,
        "cost": 3, "role": "melee",
        "desc": "Дыхание воды",
        "power": "Водоворот",
        "rarity": "SR",
    },
    {
        "id": "rimuru",
        "name": "Римуру",
        "series": "Реинкарнация в слизь",
        "color": (100, 180, 255),
        "accent": (180, 230, 255),
        "hp": 160, "dmg": 50, "speed": 1.3, "range": 160,
        "cost": 3, "role": "ranged",
        "desc": "Великий демон-лорд",
        "power": "Поглощение",
        "rarity": "SR",
    },
]

# ── DRAW HELPERS ───────────────────────────────────────────────
def txt(surf, text, font, color, x, y, center=False, shadow=True):
    if shadow:
        s = font.render(text, True, (0,0,0))
        r = s.get_rect()
        if center: r.center = (x+1, y+1)
        else: r.topleft = (x+1, y+1)
        surf.blit(s, r)
    s = font.render(text, True, color)
    r = s.get_rect()
    if center: r.center = (x, y)
    else: r.topleft = (x, y)
    surf.blit(s, r)
    return r

def hpbar(surf, x, y, w, h, cur, mx, col):
    pygame.draw.rect(surf, (20,20,30), (x,y,w,h), border_radius=h//2)
    if cur > 0:
        fw = max(0, int(w * cur / mx))
        pygame.draw.rect(surf, col, (x,y,fw,h), border_radius=h//2)
    pygame.draw.rect(surf, (80,80,100), (x,y,w,h), 1, border_radius=h//2)

def lerp(c1, c2, t):
    return tuple(int(c1[i]+(c2[i]-c1[i])*t) for i in range(3))

def collide(ax,ay,ar,bx,by,br):
    return math.hypot(ax-bx, ay-by) < ar+br

# ── AVATAR DRAWING ─────────────────────────────────────────────
def draw_avatar(surf, char_id, x, y, r, flash=False):
    """Draw a stylized avatar for each character"""
    col = next((c["color"] for c in CHARS if c["id"]==char_id), GRAY)
    acc = next((c["accent"] for c in CHARS if c["id"]==char_id), WHITE)
    if flash:
        col = WHITE
        acc = WHITE

    cx, cy = int(x), int(y)

    if char_id == "gojo":
        # White hair, blindfold, blue infinity symbol
        pygame.draw.circle(surf, (240,240,255), (cx,cy), r)  # face
        pygame.draw.circle(surf, (30,30,50), (cx,cy), r, 2)
        # Blindfold
        pygame.draw.rect(surf, (20,20,40), (cx-r+2, cy-5, r*2-4, 10), border_radius=3)
        pygame.draw.rect(surf, (60,100,200), (cx-r+4, cy-4, r*2-8, 8), border_radius=3)
        # White spiky hair
        for angle in range(0, 360, 45):
            a = math.radians(angle)
            hx = cx + int(math.cos(a)*(r+5))
            hy = cy + int(math.sin(a)*(r+5))
            pygame.draw.circle(surf, (230,230,255), (hx, hy), 5)
        # Infinity mark
        pygame.draw.circle(surf, (100,180,255), (cx-6, cy+8), 4, 2)
        pygame.draw.circle(surf, (100,180,255), (cx+6, cy+8), 4, 2)

    elif char_id == "naruto":
        # Tan face, blonde hair, whiskers, headband
        pygame.draw.circle(surf, (220,180,120), (cx,cy), r)
        pygame.draw.circle(surf, (30,30,20), (cx,cy), r, 2)
        # Blonde spiky hair
        for angle in [-60,-30,0,30,60,-90,90]:
            a = math.radians(angle - 90)
            hx = cx + int(math.cos(a)*(r+4))
            hy = cy + int(math.sin(a)*(r+4))
            pygame.draw.circle(surf, (255,200,30), (hx, hy-2), 6)
        pygame.draw.circle(surf, (255,200,30), (cx, cy-r-2), 8)
        # Headband
        pygame.draw.rect(surf, (100,120,180), (cx-r, cy-r+4, r*2, 7), border_radius=2)
        pygame.draw.rect(surf, (200,210,230), (cx-7, cy-r+5, 14, 5), border_radius=1)
        # Whiskers
        pygame.draw.line(surf, (80,50,30), (cx-r+5,cy+4), (cx-4,cy+2), 1)
        pygame.draw.line(surf, (80,50,30), (cx-r+5,cy+8), (cx-4,cy+6), 1)
        pygame.draw.line(surf, (80,50,30), (cx+4,cy+2), (cx+r-5,cy+4), 1)
        pygame.draw.line(surf, (80,50,30), (cx+4,cy+6), (cx+r-5,cy+8), 1)
        # Eyes
        pygame.draw.circle(surf, (50,120,50), (cx-6,cy+2), 3)
        pygame.draw.circle(surf, (50,120,50), (cx+6,cy+2), 3)

    elif char_id == "yuji":
        # Pink hair, tough face, tattoo marks
        pygame.draw.circle(surf, (210,170,150), (cx,cy), r)
        pygame.draw.circle(surf, (30,20,20), (cx,cy), r, 2)
        # Pink hair
        pygame.draw.circle(surf, (230,130,160), (cx, cy-r+2), r-2)
        # Tattoo marks
        pygame.draw.circle(surf, (180,80,80), (cx-8,cy+4), 3)
        pygame.draw.circle(surf, (180,80,80), (cx+8,cy+4), 3)
        # Eyes - determined
        pygame.draw.rect(surf, (60,40,40), (cx-8,cy-2,5,4), border_radius=1)
        pygame.draw.rect(surf, (60,40,40), (cx+3,cy-2,5,4), border_radius=1)
        # Mouth
        pygame.draw.line(surf, (100,60,60), (cx-5,cy+8),(cx+5,cy+8), 2)

    elif char_id == "levi":
        # Black hair undercut, grey eyes, serious
        pygame.draw.circle(surf, (190,180,185), (cx,cy), r)
        pygame.draw.circle(surf, (20,20,25), (cx,cy), r, 2)
        # Black hair
        pygame.draw.rect(surf, (30,30,35), (cx-r+2,cy-r+1,r*2-4,r-4), border_radius=4)
        # Side part
        pygame.draw.rect(surf, (30,30,35), (cx-r+2,cy-8,10,16), border_radius=2)
        # Grey eyes
        pygame.draw.circle(surf, (120,140,160), (cx-6,cy), 4)
        pygame.draw.circle(surf, (120,140,160), (cx+6,cy), 4)
        pygame.draw.circle(surf, (40,40,50), (cx-6,cy), 2)
        pygame.draw.circle(surf, (40,40,50), (cx+6,cy), 2)
        # Scar
        pygame.draw.line(surf, (160,120,120), (cx-10,cy+4),(cx-5,cy+10), 1)

    elif char_id == "zenitsu":
        # Yellow hair, scared expression, lightning mark
        pygame.draw.circle(surf, (240,220,160), (cx,cy), r)
        pygame.draw.circle(surf, (30,20,10), (cx,cy), r, 2)
        # Yellow flowing hair
        for i in range(-3,4):
            pygame.draw.ellipse(surf, (255,210,30),
                (cx+i*4-3, cy-r-4, 8, 14))
        # Teary eyes (closed/scared)
        pygame.draw.arc(surf, (60,100,140), (cx-10,cy-4,8,6), 0, math.pi, 2)
        pygame.draw.arc(surf, (60,100,140), (cx+2,cy-4,8,6), 0, math.pi, 2)
        # Tears
        pygame.draw.circle(surf, (150,200,255), (cx-6,cy+4), 2)
        pygame.draw.circle(surf, (150,200,255), (cx+6,cy+4), 2)
        # Lightning mark on cheek
        pts = [(cx+8,cy-6),(cx+5,cy-1),(cx+9,cy-1),(cx+5,cy+7)]
        if len(pts)>2: pygame.draw.lines(surf,(255,220,0),False,pts,2)

    elif char_id == "sukuna":
        # Spiky hair, tattoos all over, menacing
        pygame.draw.circle(surf, (200,160,150), (cx,cy), r)
        pygame.draw.circle(surf, (60,10,20), (cx,cy), r, 2)
        # White spiky hair
        for angle in range(-90,90,20):
            a = math.radians(angle)
            hx = cx + int(math.cos(a)*(r+3))
            hy = cy + int(math.sin(a)*(r+6))
            pygame.draw.circle(surf, (240,230,230), (hx, hy-4), 5)
        # Tattoo lines
        for i in range(3):
            pygame.draw.line(surf,(100,30,50),(cx-r+3,cy-6+i*6),(cx+r-3,cy-6+i*6),1)
        # 4 eyes (2 extra smaller)
        pygame.draw.circle(surf, (180,30,60), (cx-7,cy-2), 4)
        pygame.draw.circle(surf, (180,30,60), (cx+7,cy-2), 4)
        pygame.draw.circle(surf, (160,20,50), (cx-5,cy+7), 2)
        pygame.draw.circle(surf, (160,20,50), (cx+5,cy+7), 2)
        pygame.draw.circle(surf, (255,200,200), (cx-7,cy-2), 2)
        pygame.draw.circle(surf, (255,200,200), (cx+7,cy-2), 2)

    elif char_id == "tanjiro":
        # Black hair with red tips, scar, hanafuda earring
        pygame.draw.circle(surf, (180,150,130), (cx,cy), r)
        pygame.draw.circle(surf, (20,15,20), (cx,cy), r, 2)
        # Dark hair
        pygame.draw.circle(surf, (30,20,30), (cx,cy-6), r-4)
        # Red forehead scar
        pygame.draw.rect(surf, (180,50,50), (cx-4,cy-r+6,8,5), border_radius=2)
        # Teal eyes
        pygame.draw.circle(surf, (50,160,120), (cx-6,cy+1), 4)
        pygame.draw.circle(surf, (50,160,120), (cx+6,cy+1), 4)
        pygame.draw.circle(surf, (20,50,40), (cx-6,cy+1), 2)
        pygame.draw.circle(surf, (20,50,40), (cx+6,cy+1), 2)
        # Earring (red/white hanafuda)
        pygame.draw.circle(surf, (200,50,50), (cx+r-4,cy+4), 4)
        pygame.draw.circle(surf, (240,240,240), (cx+r-4,cy+6), 3)

    elif char_id == "rimuru":
        # Slime form - round blue face, big eyes, cute
        pygame.draw.circle(surf, (100,180,255), (cx,cy), r)
        # Highlight
        pygame.draw.circle(surf, (180,220,255), (cx-r//3,cy-r//3), r//3)
        pygame.draw.circle(surf, (50,120,220), (cx,cy), r, 2)
        # Big anime eyes
        pygame.draw.ellipse(surf, (60,40,80), (cx-10,cy-4,10,10))
        pygame.draw.ellipse(surf, (60,40,80), (cx+1,cy-4,10,10))
        pygame.draw.ellipse(surf, (180,150,220), (cx-9,cy-3,7,7))
        pygame.draw.ellipse(surf, (180,150,220), (cx+2,cy-3,7,7))
        pygame.draw.circle(surf, WHITE, (cx-7,cy-2), 2)
        pygame.draw.circle(surf, WHITE, (cx+4,cy-2), 2)
        # Smile
        pygame.draw.arc(surf, (60,40,80), (cx-6,cy+3,12,6), math.pi, 2*math.pi, 2)

    else:
        # Generic fallback
        pygame.draw.circle(surf, col, (cx,cy), r)
        pygame.draw.circle(surf, acc, (cx,cy), r, 3)

# ── PARTICLES ──────────────────────────────────────────────────
class Particle:
    def __init__(self, x, y, col, vx=None, vy=None, life=40, size=5):
        self.x, self.y = float(x), float(y)
        self.vx = vx if vx is not None else random.uniform(-3,3)
        self.vy = vy if vy is not None else random.uniform(-4,-1)
        self.col = col
        self.life = life
        self.ml = life
        self.size = size
    def update(self):
        self.x+=self.vx; self.y+=self.vy; self.vy+=0.18; self.life-=1
    def draw(self, surf):
        a = self.life/self.ml
        s = max(1, int(self.size*a))
        c = lerp(DGRAY, self.col, a)
        pygame.draw.circle(surf, c, (int(self.x),int(self.y)), s)

# ── PROJECTILE ─────────────────────────────────────────────────
class Proj:
    def __init__(self, x, y, tx, ty, dmg, col, team, r=7):
        self.x, self.y = float(x), float(y)
        d = math.hypot(tx-x, ty-y) or 1
        spd = 6
        self.vx = (tx-x)/d*spd
        self.vy = (ty-y)/d*spd
        self.dmg = dmg
        self.col = col
        self.team = team
        self.r = r
        self.alive = True
        self.trail = []
    def update(self):
        self.trail.append((self.x,self.y))
        if len(self.trail)>8: self.trail.pop(0)
        self.x+=self.vx; self.y+=self.vy
        if not (0<=self.x<=W and 0<=self.y<=H): self.alive=False
    def draw(self, surf):
        for i,(tx,ty) in enumerate(self.trail):
            t = i/max(1,len(self.trail))
            c = lerp(DGRAY, self.col, t)
            pygame.draw.circle(surf, c, (int(tx),int(ty)), max(1,self.r-3))
        pygame.draw.circle(surf, self.col, (int(self.x),int(self.y)), self.r)
        pygame.draw.circle(surf, WHITE, (int(self.x),int(self.y)), self.r, 1)

# ── UNIT ───────────────────────────────────────────────────────
class Unit:
    def __init__(self, char, team, x, y):
        self.char = char
        self.cid = char["id"]
        self.team = team
        self.x, self.y = float(x), float(y)
        self.hp = char["hp"]
        self.mhp = char["hp"]
        self.dmg = char["dmg"]
        self.spd = char["speed"]
        self.rng = char["range"]
        self.role = char["role"]
        self.col = char["color"]
        self.name = char["name"]
        self.alive = True
        self.target = None
        self.acd = 0
        self.ar = 90
        self.R = 20
        self.anim = random.randint(0,60)
        self.flash = 0
        self.dir = -1 if team==0 else 1
        self.lx = x

    def find_target(self, enemies, towers):
        best, bd = None, 9999
        for e in enemies:
            if e.alive:
                d = math.hypot(self.x-e.x, self.y-e.y)
                if d<bd: bd,best = d,e
        for t in towers:
            if t.alive and t.team!=self.team:
                d = math.hypot(self.x-t.x, self.y-t.y)
                if d<bd: bd,best = d,t
        return best, bd

    def update(self, enemies, towers, projs, parts):
        self.anim=(self.anim+1)%60
        if self.flash>0: self.flash-=1
        self.target, dist = self.find_target(enemies, towers)
        if self.target and dist<=self.rng:
            if self.acd<=0:
                self.attack(projs, parts)
                self.acd=self.ar
        else:
            if self.target:
                dx=self.target.x-self.x; dy=self.target.y-self.y
                d=math.hypot(dx,dy) or 1
                self.x+=dx/d*self.spd; self.y+=dy/d*self.spd
            else:
                self.y+=self.dir*self.spd
            self.x+=(self.lx-self.x)*0.05
        self.x=max(50,min(W-50,self.x))
        self.y=max(60,min(H-160,self.y))
        if self.acd>0: self.acd-=1

    def attack(self, projs, parts):
        if self.role in ("ranged","sniper") and self.target:
            projs.append(Proj(self.x,self.y,self.target.x,self.target.y,
                              self.dmg,self.col,self.team))
        elif self.target:
            self.target.take_dmg(self.dmg, parts)
            for _ in range(6):
                parts.append(Particle(self.target.x,self.target.y,self.col))

    def take_dmg(self, d, parts):
        self.hp-=d; self.flash=8
        if self.hp<=0:
            self.alive=False
            for _ in range(20):
                parts.append(Particle(self.x,self.y,self.col,size=8))

    def draw(self, surf):
        bob = math.sin(self.anim*0.2)*2
        cx,cy = int(self.x), int(self.y+bob)

        # Shadow
        sh = pygame.Surface((self.R*2+8,8),pygame.SRCALPHA)
        pygame.draw.ellipse(sh,(0,0,0,60),(0,0,self.R*2+8,8))
        surf.blit(sh,(cx-self.R-4,cy+self.R-2))

        # Team glow ring
        ring = BLUE if self.team==0 else RED
        pygame.draw.circle(surf, ring, (cx,cy), self.R+5, 3)

        # Avatar
        draw_avatar(surf, self.cid, cx, cy, self.R, flash=self.flash>0)

        # HP bar
        bw=self.R*2+8
        hcol = GREEN if self.hp>self.mhp*0.5 else ORANGE if self.hp>self.mhp*0.25 else RED
        hpbar(surf, cx-bw//2, cy-self.R-12, bw, 6, self.hp, self.mhp, hcol)

        # Name
        txt(surf, self.name, F_TINY, WHITE, cx, cy-self.R-20, center=True, shadow=True)

# ── TOWER ──────────────────────────────────────────────────────
class Tower:
    def __init__(self, team, x, y, king=False):
        self.team=team; self.x,self.y=float(x),float(y)
        self.king=king
        self.hp=2400 if king else 1200
        self.mhp=self.hp
        self.dmg=90 if king else 55
        self.rng=200 if king else 170
        self.alive=True
        self.acd=0; self.ar=65
        self.R=38 if king else 28
        self.anim=0; self.flash=0
        self.col=BLUE if team==0 else RED

    def update(self, enemies, projs, parts):
        self.anim=(self.anim+1)%120
        if self.flash>0: self.flash-=1
        if not self.alive: return
        tgt=None; bd=self.rng
        for e in enemies:
            if e.alive:
                d=math.hypot(self.x-e.x,self.y-e.y)
                if d<bd: bd,tgt=d,e
        if tgt and self.acd<=0:
            projs.append(Proj(self.x,self.y-20,tgt.x,tgt.y,
                              self.dmg,self.col,self.team,r=11))
            self.acd=self.ar
        if self.acd>0: self.acd-=1

    def take_dmg(self, d, parts):
        self.hp-=d; self.flash=10
        for _ in range(10):
            parts.append(Particle(self.x+random.randint(-20,20),
                                   self.y+random.randint(-30,0),self.col,size=6))
        if self.hp<=0:
            self.hp=0; self.alive=False
            for _ in range(35):
                parts.append(Particle(self.x+random.randint(-30,30),
                                       self.y+random.randint(-40,0),self.col,size=10))

    def draw(self, surf):
        cx,cy=int(self.x),int(self.y)
        col = WHITE if self.flash>0 else self.col

        if not self.alive:
            # Rubble
            pygame.draw.circle(surf,DGRAY,(cx,cy),self.R)
            txt(surf,"X",F_BIG,GRAY,cx,cy,center=True)
            return

        # Range ring (faint)
        rs=pygame.Surface((self.rng*2,self.rng*2),pygame.SRCALPHA)
        rc=(*self.col[:3],18)
        pygame.draw.circle(rs,rc,(self.rng,self.rng),self.rng)
        surf.blit(rs,(cx-self.rng,cy-self.rng))

        # Base platform
        pts_n=8 if self.king else 6
        pts=[]
        for i in range(pts_n):
            a=math.pi*2/pts_n*i-math.pi/2
            pr=self.R+6
            pts.append((cx+math.cos(a)*pr, cy+math.sin(a)*pr*0.65+6))
        if len(pts)>=3:
            pygame.draw.polygon(surf,lerp(col,BLACK,0.5),[(int(x),int(y)) for x,y in pts])

        # Tower body
        # Outer glow
        for gi in range(3,0,-1):
            gc=(*col[:3], 30*gi)
            gs=pygame.Surface((self.R*2+gi*6,self.R*2+gi*6),pygame.SRCALPHA)
            pygame.draw.circle(gs,gc,(self.R+gi*3,self.R+gi*3),self.R+gi*3)
            surf.blit(gs,(cx-self.R-gi*3,cy-self.R-gi*3))

        pygame.draw.circle(surf,lerp(col,BLACK,0.3),(cx,cy),self.R)
        pygame.draw.circle(surf,col,(cx,cy),self.R,4)

        # Crown / emblem
        if self.king:
            # Crown shape
            crown_pts=[
                (cx-12,cy-8),(cx-12,cy+4),(cx+12,cy+4),(cx+12,cy-8),
                (cx+8,cy-14),(cx,cy-10),(cx-8,cy-14)
            ]
            pygame.draw.polygon(surf,GOLD,crown_pts)
            pygame.draw.polygon(surf,lerp(GOLD,BLACK,0.3),crown_pts,2)
        else:
            team_sym = "B" if self.team==0 else "R"
            txt(surf,team_sym,F_MID,WHITE,cx,cy,center=True)

        # HP bar
        bw=self.R*2+20
        hc=GREEN if self.hp>self.mhp*0.5 else ORANGE if self.hp>self.mhp*0.25 else RED
        hpbar(surf,cx-bw//2,cy-self.R-15,bw,9,self.hp,self.mhp,hc)
        txt(surf,str(int(self.hp)),F_TINY,WHITE,cx,cy-self.R-15,center=True)

# ── CARD UI ────────────────────────────────────────────────────
CW, CH = 95, 120
CARD_Y = H - 148

def draw_card(surf, char, idx, sel, elix, cx):
    can = elix >= char["cost"]
    rect = pygame.Rect(cx, CARD_Y, CW, CH)

    # Glow if selected
    if sel:
        for gi in range(4,0,-1):
            gs=pygame.Surface((CW+gi*6,CH+gi*6),pygame.SRCALPHA)
            pygame.draw.rect(gs,(*GOLD,20*gi),(0,0,CW+gi*6,CH+gi*6),border_radius=14)
            surf.blit(gs,(cx-gi*3,CARD_Y-gi*3))

    # Card bg
    bg = lerp(DGRAY, (40,40,60), 0.5) if can else (25,25,35)
    pygame.draw.rect(surf, bg, rect, border_radius=12)

    # Color top band
    bc = char["color"] if can else GRAY
    pygame.draw.rect(surf, lerp(bc,BLACK,0.2),
                     (cx,CARD_Y,CW,10),
                     border_top_left_radius=12, border_top_right_radius=12)

    # Border
    bord = GOLD if sel else (bc if can else GRAY)
    pygame.draw.rect(surf, bord, rect, 2, border_radius=12)

    # Avatar (small)
    draw_avatar(surf, char["id"], cx+CW//2, CARD_Y+42, 22)

    # Name
    name = char["name"]
    txt(surf, name, F_TINY, WHITE if can else GRAY,
        cx+CW//2, CARD_Y+72, center=True, shadow=True)

    # Rarity
    rar_col = {"UR":GOLD,"SR":(200,100,255),"R":CYAN}.get(char["rarity"],WHITE)
    txt(surf, char["rarity"], F_TINY, rar_col,
        cx+CW//2, CARD_Y+86, center=True, shadow=False)

    # Cost gem
    gem_col = PURPLE if can else GRAY
    pygame.draw.circle(surf, gem_col, (cx+CW-14, CARD_Y+14), 13)
    pygame.draw.circle(surf, lerp(gem_col,WHITE,0.4), (cx+CW-14,CARD_Y+14), 13, 2)
    txt(surf, str(char["cost"]), F_SMALL, WHITE, cx+CW-14, CARD_Y+14, center=True, shadow=False)

    # Hotkey
    txt(surf, str(idx+1), F_TINY, GOLD, cx+CW//2, CARD_Y-14, center=True, shadow=True)

    # Dimmed overlay if can't afford
    if not can:
        dm=pygame.Surface((CW,CH),pygame.SRCALPHA)
        pygame.draw.rect(dm,(0,0,0,100),(0,0,CW,CH),border_radius=12)
        surf.blit(dm,rect.topleft)

# ── ELIXIR BAR ─────────────────────────────────────────────────
def draw_elixir(surf, elix):
    bx,by = 10, H-26
    bw,bh = W-20, 16
    # Background
    pygame.draw.rect(surf,(15,10,30),(bx,by,bw,bh),border_radius=8)
    # Fill
    if elix>0:
        fw=int(bw*elix/10)
        # Gradient effect using two rects
        pygame.draw.rect(surf,lerp(PURPLE,(180,100,255),0.5),(bx,by,fw,bh),border_radius=8)
        # Shine
        pygame.draw.rect(surf,lerp(PURPLE,WHITE,0.3),(bx,by,fw,bh//2),
                         border_top_left_radius=8,border_top_right_radius=8)
    # Pips
    for i in range(1,10):
        px=bx+int(bw*i/10)
        pygame.draw.line(surf,(30,20,50),(px,by),(px,by+bh),2)
    pygame.draw.rect(surf,(100,60,180),(bx,by,bw,bh),2,border_radius=8)
    txt(surf,f"MANA  {int(elix)}/10",F_TINY,WHITE,bx+bw//2,by+bh//2,center=True,shadow=False)

# ── GAME ───────────────────────────────────────────────────────
class Game:
    def __init__(self):
        self.state="menu"
        self._dead_p=set(); self._dead_e=set()
        self.reset()

    def reset(self):
        self.units=[]
        self.projs=[]
        self.parts=[]
        self._dead_p=set(); self._dead_e=set()

        # Towers — player bottom, enemy top
        self.pt=[Tower(0,130,680),Tower(0,350,680),Tower(0,240,760,True)]
        self.et=[Tower(1,130,140),Tower(1,350,140),Tower(1,240,70,True)]
        self.all_t=self.pt+self.et

        self.elix=5.0
        self.erate=0.018
        self.hand=random.sample(CHARS,4)
        self.sel=0

        self.enemy_elix=5.0
        self.ecd=200

        self.gtime=180*FPS
        self.overtime=False
        self.ottime=60*FPS

        self.sp=0; self.se=0
        self.msgs=[]
        self.result=None

    def msg(self,text,col):
        self.msgs.append([text,col,150])

    # ── MENU ──────────────────────────────────────────────────
    def draw_menu(self):
        screen.fill(BG)

        # Animated bg stars
        t=time.time()
        for i in range(40):
            bx=int(W*(i*0.137%1))
            by=int(H*(i*0.241%1))
            br=int(1+2*abs(math.sin(t*0.7+i)))
            bc=CHARS[i%len(CHARS)]["color"]
            a=int(80+80*abs(math.sin(t*0.5+i*0.3)))
            ss=pygame.Surface((br*4,br*4),pygame.SRCALPHA)
            pygame.draw.circle(ss,(*bc,a),(br*2,br*2),br)
            screen.blit(ss,(bx-br*2,by-br*2))

        # Title panel
        pygame.draw.rect(screen,(20,15,40),(0,0,W,100))
        pygame.draw.line(screen,PURPLE,(0,100),(W,100),2)
        txt(screen,"ANIME CLASH",F_TITLE,GOLD,W//2,35,center=True,shadow=True)
        txt(screen,"Битва аниме персонажей",F_SMALL,CYAN,W//2,72,center=True)

        # Character cards grid
        txt(screen,"ПЕРСОНАЖИ",F_MID,WHITE,W//2,115,center=True)

        cols=2
        cw2,ch2=200,80
        for i,ch in enumerate(CHARS):
            gx=(i%cols)*(cw2+8)+20
            gy=135+(i//cols)*(ch2+6)
            r=pygame.Rect(gx,gy,cw2,ch2)

            # Card bg
            pygame.draw.rect(screen,lerp(ch["color"],BLACK,0.7),r,border_radius=10)
            pygame.draw.rect(screen,ch["color"],r,2,border_radius=10)

            # Avatar
            draw_avatar(screen,ch["id"],gx+35,gy+ch2//2,28)

            # Info
            txt(screen,ch["name"],F_SMALL,WHITE,gx+72,gy+10,shadow=True)
            txt(screen,ch["series"],F_TINY,lerp(ch["color"],WHITE,0.5),gx+72,gy+26,shadow=False)
            txt(screen,ch["power"],F_TINY,ch["accent"],gx+72,gy+40,shadow=False)

            # Stats
            rar_col={"UR":GOLD,"SR":(200,100,255)}.get(ch["rarity"],WHITE)
            txt(screen,ch["rarity"],F_TINY,rar_col,gx+72,gy+55,shadow=False)
            txt(screen,f"ATK:{ch['dmg']} HP:{ch['hp']}",F_TINY,GRAY,gx+72,gy+65,shadow=False)

        # Play button
        by2=H-130
        btn=pygame.Rect(W//2-130,by2,260,58)
        # Pulsing glow
        pulse=abs(math.sin(t*2))
        for gi in range(5,0,-1):
            gs=pygame.Surface((260+gi*8,58+gi*8),pygame.SRCALPHA)
            pygame.draw.rect(gs,(*GOLD,int(15*pulse*gi)),
                             (0,0,260+gi*8,58+gi*8),border_radius=16)
            screen.blit(gs,(W//2-130-gi*4,by2-gi*4))
        pygame.draw.rect(screen,lerp(INDIGO,BLACK,0.2),btn,border_radius=16)
        pygame.draw.rect(screen,GOLD,btn,3,border_radius=16)
        txt(screen,"НАЧАТЬ БОЙ",F_BIG,GOLD,W//2,by2+29,center=True,shadow=True)

        txt(screen,"1-4 = карта  |  Клик по нижней половине = выставить",
            F_TINY,GRAY,W//2,H-60,center=True)
        txt(screen,"Уничтожь все башни врага за 3 минуты!",
            F_TINY,CYAN,W//2,H-44,center=True)

        return btn

    # ── FIELD ─────────────────────────────────────────────────
    def draw_field(self):
        # Enemy half
        pygame.draw.rect(screen,FIELD_T,(0,50,W,380))
        # Player half
        pygame.draw.rect(screen,FIELD_B,(0,430,W,H-430))

        # Lane lines
        for lx in [130,240,350]:
            pygame.draw.line(screen,(255,255,255,30),(lx,50),(lx,H-160),1)

        # River
        pygame.draw.rect(screen,RIVER,(0,380,W,58))
        t=time.time()
        for i in range(8):
            rx=20+i*56+int(8*math.sin(t*1.5+i))
            ry=400+int(4*math.sin(t+i*0.8))
            rsurf=pygame.Surface((40,8),pygame.SRCALPHA)
            pygame.draw.ellipse(rsurf,(100,150,255,80),(0,0,40,8))
            screen.blit(rsurf,(rx,ry))

        # Bridges
        for bx in [115,310]:
            pygame.draw.rect(screen,BRIDGE,(bx,375,50,68),border_radius=4)
            pygame.draw.rect(screen,lerp(BRIDGE,BLACK,0.3),(bx,375,50,68),2,border_radius=4)
            # Planks
            for pi in range(5):
                pygame.draw.line(screen,lerp(BRIDGE,WHITE,0.2),
                                 (bx+3,378+pi*13),(bx+47,378+pi*13),1)

        # Border
        pygame.draw.rect(screen,(60,60,80),(0,50,W,H-210),3)
        # Middle divider
        pygame.draw.line(screen,GOLD,(0,409),(W,409),1)

    # ── UPDATE ────────────────────────────────────────────────
    def update(self):
        if self.state!="play": return

        self.elix=min(10,self.elix+self.erate)
        self.gtime-=1
        if self.gtime<=0 and not self.overtime:
            self.overtime=True
            self.erate=0.036
            self.msg("ДОПОЛНИТЕЛЬНОЕ ВРЕМЯ! Двойная мана!",GOLD)
        if self.overtime:
            self.ottime-=1
            if self.ottime<=0:
                self.end_game(); return

        # Enemy AI
        self.ecd-=1
        self.enemy_elix=min(10,self.enemy_elix+self.erate)
        if self.ecd<=0 and self.enemy_elix>=3:
            afr=[c for c in CHARS if c["cost"]<=self.enemy_elix]
            if afr:
                ch=random.choice(afr)
                lx=random.choice([120,240,360])
                self.units.append(Unit(ch,1,lx,160))
                self.enemy_elix-=ch["cost"]
            self.ecd=random.randint(140,280)

        pa=[u for u in self.units if u.alive and u.team==0]
        ea=[u for u in self.units if u.alive and u.team==1]

        for u in pa:
            u.update(ea,[t for t in self.et if t.alive],self.projs,self.parts)
        for u in ea:
            u.update(pa,[t for t in self.pt if t.alive],self.projs,self.parts)
        for t in self.pt:
            t.update(ea,self.projs,self.parts)
        for t in self.et:
            t.update(pa,self.projs,self.parts)

        for p in self.projs:
            p.update()
            if p.alive:
                tgts=(ea if p.team==0 else pa)+\
                      [t for t in (self.et if p.team==0 else self.pt) if t.alive]
                for tg in tgts:
                    if collide(p.x,p.y,p.r,tg.x,tg.y,tg.R):
                        tg.take_dmg(p.dmg,self.parts)
                        p.alive=False; break

        self.projs=[p for p in self.projs if p.alive]
        self.units=[u for u in self.units if u.alive]
        for p in self.parts: p.update()
        self.parts=[p for p in self.parts if p.life>0]

        # Score towers
        for t in self.et:
            if not t.alive and t not in self._dead_e:
                self._dead_e.add(t); self.sp+=1
                self.msg("Башня врага пала! +1 корона",GOLD)
        for t in self.pt:
            if not t.alive and t not in self._dead_p:
                self._dead_p.add(t); self.se+=1
                self.msg("Наша башня разрушена!",RED)

        if not self.pt[2].alive or not self.et[2].alive:
            self.end_game()

        self.msgs=[[t,c,ti-1] for t,c,ti in self.msgs if ti>0]

    def end_game(self):
        if self.sp>self.se: self.result="win"
        elif self.se>self.sp: self.result="lose"
        elif not self.pt[2].alive: self.result="lose"
        elif not self.et[2].alive: self.result="win"
        else: self.result="draw"
        self.state="result"

    def deploy(self, char, mx, my):
        if my<430 or my>H-150 or mx<10 or mx>W-10:
            self.msg("Ставь в нижней половине поля!",RED); return False
        if self.elix<char["cost"]:
            self.msg("Не хватает маны!",PURPLE); return False
        self.units.append(Unit(char,0,mx,my))
        self.elix-=char["cost"]
        self.msg(f"{char['name']} вступает в бой!",char["color"])
        return True

    # ── DRAW PLAY ─────────────────────────────────────────────
    def draw_play(self):
        screen.fill(BG)
        self.draw_field()

        for t in self.et: t.draw(screen)
        for t in self.pt: t.draw(screen)
        for p in self.parts: p.draw(screen)
        for p in self.projs: p.draw(screen)
        for u in self.units: u.draw(screen)

        # ── TOP BAR ───────────────────────────────────────────
        pygame.draw.rect(screen,(10,8,25),(0,0,W,52))
        pygame.draw.line(screen,PURPLE,(0,52),(W,52),1)

        # Timer
        if not self.overtime:
            rem=self.gtime//FPS
            tc=RED if rem<30 else WHITE
            txt(screen,f"{rem//60}:{rem%60:02d}",F_BIG,tc,W//2,26,center=True)
        else:
            ot=self.ottime//FPS
            txt(screen,f"OT {ot}s",F_BIG,GOLD,W//2,26,center=True)

        # Crowns
        txt(screen,f"Crown {self.sp}",F_MID,BLUE,70,26,center=True)
        txt(screen,f"Crown {self.se}",F_MID,RED,W-70,26,center=True)

        # ── BOTTOM UI ─────────────────────────────────────────
        pygame.draw.rect(screen,(10,8,25),(0,H-160,W,160))
        pygame.draw.line(screen,PURPLE,(0,H-160),(W,H-160),1)

        # Cards
        card_xs=[8,108,208,308]
        for i,(ch,cx) in enumerate(zip(self.hand,card_xs)):
            draw_card(screen,ch,i,i==self.sel,self.elix,cx)

        draw_elixir(screen,self.elix)

        # Enemy mana (small)
        pygame.draw.rect(screen,(15,10,30),(W-105,55,100,10),border_radius=5)
        fw2=int(100*self.enemy_elix/10)
        if fw2>0:
            pygame.draw.rect(screen,lerp(RED,PURPLE,0.4),(W-105,55,fw2,10),border_radius=5)
        pygame.draw.rect(screen,(80,40,100),(W-105,55,100,10),2,border_radius=5)
        txt(screen,"ENM",F_TINY,GRAY,W-55,55,center=True,shadow=False)

        # Messages
        for j,(t,c,ti) in enumerate(reversed(self.msgs[-4:])):
            a=min(1.0,ti/40)
            col=lerp(DGRAY,c,a)
            txt(screen,t,F_TINY,col,W//2,H-175-j*18,center=True,shadow=True)

    # ── RESULT ────────────────────────────────────────────────
    def draw_result(self):
        screen.fill(BG)
        self.draw_field()
        for t in self.et: t.draw(screen)
        for t in self.pt: t.draw(screen)

        ov=pygame.Surface((W,H),pygame.SRCALPHA)
        pygame.draw.rect(ov,(0,0,0,150),(0,0,W,H))
        screen.blit(ov,(0,0))

        pw=380; ph=340
        px=(W-pw)//2; py=(H-ph)//2
        pygame.draw.rect(screen,(20,16,40),(px,py,pw,ph),border_radius=20)

        if self.result=="win":
            pygame.draw.rect(screen,GOLD,(px,py,pw,ph),3,border_radius=20)
            txt(screen,"ПОБЕДА!",F_TITLE,GOLD,W//2,py+45,center=True,shadow=True)
            txt(screen,"Враг повержен!",F_MID,WHITE,W//2,py+90,center=True)
        elif self.result=="lose":
            pygame.draw.rect(screen,RED,(px,py,pw,ph),3,border_radius=20)
            txt(screen,"ПОРАЖЕНИЕ",F_TITLE,RED,W//2,py+45,center=True,shadow=True)
            txt(screen,"Попробуй ещё раз!",F_MID,WHITE,W//2,py+90,center=True)
        else:
            pygame.draw.rect(screen,GRAY,(px,py,pw,ph),3,border_radius=20)
            txt(screen,"НИЧЬЯ",F_TITLE,WHITE,W//2,py+45,center=True,shadow=True)

        txt(screen,f"Твои короны: {self.sp}",F_MID,BLUE,W//2,py+130,center=True)
        txt(screen,f"Короны врага: {self.se}",F_MID,RED,W//2,py+158,center=True)

        btn=pygame.Rect(W//2-110,py+200,220,52)
        pygame.draw.rect(screen,GREEN,btn,border_radius=14)
        pygame.draw.rect(screen,WHITE,btn,2,border_radius=14)
        txt(screen,"Играть снова",F_MID,WHITE,W//2,py+226,center=True,shadow=True)

        mbtn=pygame.Rect(W//2-110,py+264,220,46)
        pygame.draw.rect(screen,DGRAY,mbtn,border_radius=14)
        pygame.draw.rect(screen,GRAY,mbtn,2,border_radius=14)
        txt(screen,"Меню",F_MID,WHITE,W//2,py+287,center=True)

        return btn,mbtn

    # ── RUN ───────────────────────────────────────────────────
    def run(self):
        menu_btn=None; rbtn=None; mbtn=None
        while True:
            for ev in pygame.event.get():
                if ev.type==pygame.QUIT:
                    pygame.quit(); sys.exit()

                if self.state=="menu":
                    if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                        if menu_btn and menu_btn.collidepoint(ev.pos):
                            self.state="play"

                elif self.state=="play":
                    if ev.type==pygame.KEYDOWN:
                        if ev.key==pygame.K_1: self.sel=0
                        elif ev.key==pygame.K_2: self.sel=1
                        elif ev.key==pygame.K_3: self.sel=2
                        elif ev.key==pygame.K_4: self.sel=3
                        elif ev.key==pygame.K_ESCAPE: self.state="menu"
                    if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                        mx,my=ev.pos
                        # Check card click
                        cxs=[8,108,208,308]
                        clicked=False
                        for i,cx in enumerate(cxs):
                            if pygame.Rect(cx,CARD_Y,CW,CH).collidepoint(mx,my):
                                self.sel=i; clicked=True; break
                        if not clicked:
                            ch=self.hand[self.sel]
                            if self.deploy(ch,mx,my):
                                self.hand[self.sel]=random.choice(CHARS)

                elif self.state=="result":
                    if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
                        if rbtn and rbtn.collidepoint(ev.pos):
                            self.reset(); self.state="play"
                        if mbtn and mbtn.collidepoint(ev.pos):
                            self.reset(); self.state="menu"

            self.update()

            if self.state=="menu":
                menu_btn=self.draw_menu()
            elif self.state=="play":
                self.draw_play()
            elif self.state=="result":
                rbtn,mbtn=self.draw_result()

            pygame.display.flip()
            clock.tick(FPS)

if __name__=="__main__":
    Game().run()
