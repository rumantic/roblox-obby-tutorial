"""Roblox obby (part 2): warm-up course + 5 themed worlds -> place/obby-worlds.rbxlx.

Run: python src/build_worlds.py
"""
import math
import os
import random
import runpy

HERE = os.path.dirname(os.path.abspath(__file__))
g = runpy.run_path(os.path.join(HERE, "build_course.py"), run_name="helpers")
item, part, vec, number = g["item"], g["part"], g["vec"], g["number"]
random.seed(11)

PLASTIC, NEON, ICE, BRICK, SMOOTH, SNOW = 272, 288, 1536, 848, 272, 1328
BALL, CYL = 0, 2
WHITE, BLACK = (245, 245, 250), (15, 10, 30)
RAINBOW = g["RAINBOW"]
Y = 50.0


def v3(name, value):
    return item("Vector3Value", name, vec("Value", value))


class World:
    def __init__(self, index, color):
        self.x = index * 1500.0
        self.z = 0.0
        self.y = Y
        self.stage = 0
        self.color = color
        self.parts, self.decor = [], []
        self.pad(start=True)

    def add(self, name, dx, dy, z, size, color, mat=PLASTIC, **kw):
        self.parts.append(part(name, (self.x + dx, self.y + dy, z), size, color, mat, **kw))

    def deco(self, dx, y, z, size, color, mat=PLASTIC, name="Decor", **kw):
        kw.setdefault("collide", False)
        self.decor.append(part(name, (self.x + dx, y, z), size, color, mat, **kw))

    def pad(self, start=False):
        name = "Start" if start else f"Checkpoint_{self.stage}"
        self.add(name, 0, 0, self.z + 6, (12, 1, 12), self.color, SMOOTH if start else NEON)
        self.z += 12
        self.stage += 1

    def steps(self, name, offsets, size, color, mat=PLASTIC, gap=5, kids=lambda i: ()):
        """Прыжки по отдельным платформам."""
        for i, dx in enumerate(offsets):
            self.add(name, dx, 0, self.z + gap + size / 2, (size, 1, size), color, mat,
                     children=list(kids(i)))
            self.z += gap + size
        self.z += gap

    def road(self, length, width, color, mat=PLASTIC):
        self.add("Road", 0, 0, self.z + length / 2, (width, 1, length), color, mat)
        start = self.z
        self.z += length
        return start

    def finish(self):
        z = self.z - 6
        for dx in (-6, 6):
            self.deco(dx, self.y + 6, z + 4, (1.5, 11, 1.5), self.color, NEON)
        self.deco(0, self.y + 12, z + 4, (13.5, 1.5, 1.5), self.color, NEON)


# ---------- Мир 1. Лавовый город ----------
def lava():
    w = World(1, (255, 130, 40))
    roof = (110, 75, 70)
    # крыши
    for i, dx in enumerate((0, 4, -3, 3, 0)):
        z = w.z + 5 + 4
        w.add("Roof", dx, 0, z, (8, 1, 8), roof, BRICK)
        w.deco(dx, w.y - 12.5, z, (7.4, 24, 7.4), (80, 55, 60), BRICK)
        for h in (-4, -9, -14):
            w.deco(dx, w.y + h, z - 3.75, (4, 2, 0.2), (255, 200, 90), NEON)
        w.z += 13
    w.z += 5
    w.pad()
    # падающие платформы
    w.steps("Fall", (0, 3, -3, 2, -2, 0), 5, (200, 90, 50), gap=4, kids=lambda i: [number("Delay", 0.8)])
    w.pad()
    # лавовые полосы на дороге
    start = w.road(50, 10, (70, 60, 65), BRICK)
    for k in range(1, 6):
        w.add("Kill", 0, 0.6, start + k * 8.3, (10, 0.4, 2.5), (255, 90, 0), NEON)
    w.pad()
    # движущиеся стены
    start = w.road(48, 14, (90, 80, 85), BRICK)
    for k in range(4):
        side = 1 if k % 2 else -1
        w.add("Pusher", side * 3, 3.5, start + 8 + k * 11, (8, 6, 2), (180, 70, 50), BRICK,
              children=[v3("Offset", (-side * 6, 0, 0)), number("Period", 3.4 + k * 0.3)])
    w.pad()
    w.finish()
    w.deco(0, 18, w.z / 2, (220, 2, w.z + 160), (255, 85, 0), NEON, name="Lava")
    for i in range(30):
        h = random.uniform(30, 90)
        w.deco(random.choice((-1, 1)) * random.uniform(35, 90), 18 + h / 2, random.uniform(-20, w.z + 20),
               (14, h, 14), (60, 45, 55), BRICK)
    return w


# ---------- Мир 2. Ледяная планета ----------
def ice():
    w = World(2, (90, 200, 255))
    ice_color = (175, 230, 255)
    start = w.road(50, 9, ice_color, ICE)
    for k, dx in enumerate((-2.5, 2.5, -2.5, 2.5)):
        w.add("Road", dx, 1.5, start + 10 + k * 10, (4, 2, 2), WHITE, SNOW)
    w.pad()
    # ледяные мосты
    for dx in (0, 4, -4, 0):
        w.add("Road", dx, 0, w.z + 8, (2.2, 1, 14), ice_color, ICE)
        w.z += 16
    w.z += 2
    w.pad()
    # замерзающие платформы: постоял — провалился
    w.steps("Freeze", (0, -3, 3, -2, 2, 0), 5, (120, 210, 255), ICE, gap=4.5,
            kids=lambda i: [number("Delay", 1.2)])
    w.pad()
    # снежная буря
    start = w.road(52, 12, (225, 240, 255), SNOW)
    for k in range(3):
        z = start + 10 + k * 16
        w.add("Wind", 0, 4, z, (12, 8, 9), WHITE, collide=False, transparency=0.9,
              children=[v3("Push", (10 if k % 2 else -10, 0, 0)), number("Phase", k * 2)])
    w.pad()
    w.finish()
    for i in range(60):
        dx, z = random.choice((-1, 1)) * random.uniform(22, 80), random.uniform(-20, w.z + 20)
        h = random.uniform(12, 40)
        w.deco(dx, Y - 30 + h / 2, z, (h / 5, h, h / 5), (150, 215, 255), ICE, yaw=random.randrange(90))
        w.deco(dx, Y - 30 + h, z, (h / 3, h / 3, h / 3), WHITE, SNOW, shape=BALL)
    return w


# ---------- Мир 3. Сладкая ловушка ----------
def candy():
    w = World(3, (255, 110, 180))
    colors = ((255, 120, 170), (140, 230, 120), (255, 220, 90), (150, 190, 255))
    w.steps("Road", (0, 4, -3, 3, 0), 5, (200, 140, 80), gap=5)
    w.pad()
    # прыгающие мармеладки: подбрасывают вверх
    for i in range(4):
        z = w.z + 5 + 3
        w.add("Bounce", 0, 0, z, (6, 2, 6), colors[i], NEON)
        w.z += 11
        w.y += 7
        w.add("Road", 0, 0, w.z + 4 + 3, (8, 1, 6), (240, 200, 150))
        w.z += 10
    w.z += 4
    w.pad()
    # гигантские леденцы качаются над дорожкой
    start = w.road(44, 7, (255, 190, 220))
    for i, (dz, period) in enumerate(((10, 3.1), (22, 2.6), (34, 3.4))):
        pivot = (w.x, w.y + 13.7, start + dz)
        kids = lambda: [v3("Pivot", pivot), number("Period", period), number("Phase", i * 1.9)]
        w.add("Hammer", 0, 2.7, start + dz, (2, 4.2, 4.2), colors[i], NEON, shape=CYL,
              collide=False, children=kids())
        w.add("Hammer", 0, 8.4, start + dz, (0.6, 11, 0.6), WHITE, collide=False, children=kids())
    w.pad()
    # шоколадные плитки
    w.steps("Fall", (0, 3, -2, 2, 0), 5, (110, 60, 30), gap=4.5, kids=lambda i: [number("Delay", 0.9)])
    w.pad()
    w.finish()
    w.deco(0, 18, w.z / 2, (200, 2, w.z + 160), (95, 50, 25), SMOOTH, name="Chocolate")
    for i in range(34):
        dx, z = random.choice((-1, 1)) * random.uniform(20, 70), random.uniform(-20, w.z + 20)
        h, color = random.uniform(30, 65), random.choice(colors)
        w.deco(dx, 18 + h / 2, z, (1.5, h, 1.5), WHITE)
        w.deco(dx, 18 + h, z, (2, 12, 12), color, NEON, shape=CYL, yaw=random.randrange(180))
        w.deco(dx * 0.8, 20, z + 9, (9, 9, 9), random.choice(colors), shape=BALL)
    return w


# ---------- Мир 4. Космическая бездна (низкая гравитация) ----------
def space():
    w = World(4, (130, 90, 255))
    star = (90, 120, 255)
    w.steps("Road", (0, 5, -5, 4, 0), 6, star, NEON, gap=10)
    w.pad()
    w.steps("Vanish", (0, -4, 4, -3, 0), 7, (255, 225, 120), NEON, gap=9,
            kids=lambda i: [number("Delay", i * 0.9)])
    w.pad()
    # чёрные дыры тянут к себе
    start = w.road(70, 14, (55, 45, 100))
    for k in range(3):
        side = 9 if k % 2 else -9
        w.add("Hole", side, 4, start + 15 + k * 20, (6, 6, 6), (5, 0, 10), SMOOTH, shape=BALL, collide=False)
        for i in range(12):
            a = math.radians(i * 30)
            w.deco(side + 5 * math.cos(a), w.y + 4, start + 15 + k * 20 + 5 * math.sin(a),
                   (1.2, 0.6, 2.4), (200, 90, 255), NEON, yaw=-i * 30)
    w.pad()
    w.steps("Road", (0, 6, -6, 0), 5, (255, 255, 255), NEON, gap=11)
    w.pad()
    w.finish()
    for i in range(260):
        s = random.uniform(0.6, 2.2)
        w.deco(random.choice((-1, 1)) * random.uniform(25, 200), random.uniform(-20, 170),
               random.uniform(-100, w.z + 100), (s, s, s), WHITE, NEON, shape=BALL)
    for i in range(7):
        s = random.uniform(30, 70)
        w.deco(random.choice((-1, 1)) * random.uniform(110, 250), random.uniform(20, 150),
               random.uniform(0, w.z), (s, s, s), random.choice(RAINBOW), shape=BALL)
    return w


# ---------- Мир 5. Сломанная реальность ----------
def broken():
    w = World(5, (200, 40, 255))
    violet = (170, 60, 255)
    # невидимые платформы: изредка мерцают
    w.steps("Ghost", (0, 3, -2, 3, 0), 6, violet, NEON, gap=4, kids=lambda i: [number("Delay", i * 0.5)])
    w.pad()
    # зона лёгкой гравитации: огромные пропасти
    start = w.z
    w.steps("Road", (0, 5, -5, 0), 5, (255, 60, 140), NEON, gap=13)
    w.add("Gravity", 0, 15, (start + w.z) / 2, (30, 40, w.z - start), (80, 255, 200), collide=False,
          transparency=0.93, children=[number("Value", 55)])
    w.pad()
    # исчезающие и падающие вперемешку
    for i, dx in enumerate((0, 4, -3, 3, -2, 0)):
        name, delay = ("Vanish", i * 0.7) if i % 2 else ("Fall", 0.7)
        w.add(name, dx, 0, w.z + 4.5 + 2.5, (5, 1, 5), violet if i % 2 else (60, 230, 255), NEON,
              children=[number("Delay", delay)])
        w.z += 9.5
    w.z += 4.5
    w.pad()
    # вертушки на узкой арене
    start = w.road(50, 16, (40, 20, 60))
    for dz, speed in ((14, 2.2), (30, -2.6), (42, 1.9)):
        w.add("Spinner", 0, 1.6, start + dz, (15, 1, 1), (255, 40, 200), NEON, collide=False,
              children=[number("Speed", speed)])
    w.pad()
    w.finish()
    # перевёрнутый город над головой
    for i in range(46):
        dx, z = random.uniform(-90, 90), random.uniform(-20, w.z + 20)
        h = random.uniform(15, 55)
        w.deco(dx, 160 - h / 2, z, (10, h, 10), (35, 20, 55), yaw=random.randrange(45))
        w.deco(dx, 159 - h, z, (10.4, 1, 10.4), random.choice((violet, (60, 230, 255))), NEON)
    for i in range(50):
        s = random.uniform(2, 7)
        w.deco(random.choice((-1, 1)) * random.uniform(22, 90), random.uniform(20, 100),
               random.uniform(0, w.z), (s, s, s), random.choice((violet, BLACK, (255, 40, 200))),
               NEON, yaw=random.randrange(90))
    return w


worlds = [lava(), ice(), candy(), space(), broken()]
folders = [item("Folder", "W0", children=g["parts"])]
scenery = [item("Folder", "W0", children=g["decor"])]
for i, w in enumerate(worlds, 1):
    folders.append(item("Folder", f"W{i}", children=w.parts))
    scenery.append(item("Folder", f"W{i}", children=w.decor))


def script(cls, name, filename):
    with open(os.path.join(HERE, filename), encoding="utf-8") as f:
        src = f.read()
    assert "]]>" not in src
    return item(cls, name, f'<ProtectedString name="Source"><![CDATA[{src}]]></ProtectedString>')


services = [
    item("Workspace", "Workspace",
         '<bool name="StreamingEnabled">false</bool>'
         f'<Ref name="CurrentCamera">{g["camera_ref"]}</Ref>',
         [g["camera"], item("Folder", "Worlds", children=folders),
          item("Folder", "Decor", children=scenery)]),
    item("Lighting", "Lighting", children=[item(
        "BloomEffect", "Bloom", '<float name="Intensity">0.35</float>'
        '<float name="Size">20</float><float name="Threshold">1.6</float>')]),
    item("ServerScriptService", "ServerScriptService",
         children=[script("Script", "ObbyServer", "worlds_server.lua")]),
    item("StarterPlayer", "StarterPlayer", children=[
        item("StarterPlayerScripts", "StarterPlayerScripts",
             children=[script("LocalScript", "ObbyClient", "worlds_client.lua")])]),
]
PLACE = os.path.join(HERE, "..", "place")
os.makedirs(PLACE, exist_ok=True)
out = os.path.join(PLACE, "obby-worlds.rbxlx")
with open(out, "w", encoding="utf-8") as f:
    f.write('<roblox version="4">' + "".join(services) + "</roblox>")
print(out, sum(len(w.parts) for w in worlds) + len(g["parts"]), "gameplay parts,",
      "stages:", [w.stage - 1 for w in worlds])
