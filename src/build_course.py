"""Roblox obby (part 1): one course with 9 stages -> place/obby-course.rbxlx.

Also used as a library by build_worlds.py (helpers: item, part, vec, number).
Run: python src/build_course.py
"""
import itertools
import math
import os
import random
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = os.path.join(HERE, "..", "place")
ids = itertools.count(1)
random.seed(5)

PLASTIC, NEON, WOOD, ICE = 272, 288, 512, 1536


def item(cls, name, props="", children=()):
    return (f'<Item class="{cls}" referent="RBX{next(ids)}"><Properties>'
            f'<string name="Name">{escape(name)}</string>{props}</Properties>'
            f'{"".join(children)}</Item>')


def vec(tag, v):
    return (f'<Vector3 name="{tag}"><X>{v[0]}</X><Y>{v[1]}</Y><Z>{v[2]}</Z></Vector3>')


def part(name, pos, size, color, material=PLASTIC, cls="Part", children=(),
         collide=True, transparency=0, turn=False, yaw=0, shape=None):
    r, g, b = color
    rot = "".join(f"<R{i}{j}>{int(i == j)}</R{i}{j}>" for i in range(3) for j in range(3))
    if turn:  # разворот на 180°: спавн смотрит вдоль трассы (+Z)
        rot = "<R00>-1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>1</R11><R12>0</R12><R20>0</R20><R21>0</R21><R22>-1</R22>"
    if yaw:
        c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        rot = (f"<R00>{c}</R00><R01>0</R01><R02>{s}</R02><R10>0</R10><R11>1</R11><R12>0</R12>"
               f"<R20>{-s}</R20><R21>0</R21><R22>{c}</R22>")
    props = (
        '<bool name="Anchored">true</bool>'
        f'<bool name="CanCollide">{str(collide).lower()}</bool>'
        f'<CoordinateFrame name="CFrame"><X>{pos[0]}</X><Y>{pos[1]}</Y><Z>{pos[2]}</Z>{rot}</CoordinateFrame>'
        f'<Color3uint8 name="Color3uint8">{0xFF000000 | r << 16 | g << 8 | b}</Color3uint8>'
        f'<token name="Material">{material}</token>'
        f'<float name="Transparency">{transparency}</float>'
        '<token name="TopSurface">0</token><token name="BottomSurface">0</token>'
        + vec("size", size))
    if shape is not None:
        props += f'<token name="shape">{shape}</token>'
    if not collide:
        props += '<bool name="CastShadow">false</bool>'
    return item(cls, name, props, children)


def number(name, value):
    return item("NumberValue", name, f'<double name="Value">{value}</double>')


def offset(v):
    return item("Vector3Value", "Offset", vec("Value", v))


GREEN, BLUE, YELLOW = (75, 200, 90), (60, 140, 255), (255, 205, 50)
RED, PURPLE, ORANGE = (255, 45, 40), (160, 90, 230), (255, 140, 40)
WHITE, BROWN, ICEBLUE = (240, 240, 240), (140, 90, 50), (170, 225, 255)

RAINBOW = [(235, 50, 60), (255, 205, 40), (60, 205, 80), (40, 150, 255), (170, 80, 235)]


def arrow():
    return item("BoolValue", "Arrow")


parts = []
decor = []
y = 50.0      # центр плит; верх = y + 0.5
z = 0.0       # передний край уже построенного


def pad(stage):
    """Чекпоинт 12x12. stage=0 — старт."""
    global z
    cz = z + 6
    if stage == 0:
        parts.append(part("Start", (0, y, cz), (12, 1, 12), GREEN, cls="SpawnLocation", turn=True))
    else:
        parts.append(part(f"Checkpoint_{stage}", (0, y, cz), (12, 1, 12), GREEN, NEON))
    z += 12


# 1. прыжки по блокам
pad(0)
for i, x in enumerate((0, 3, -2, 2, -3, 0)):
    gap = 4 + i % 3 * 0.5
    parts.append(part("Block", (x, y, z + gap + 2), (4, 1, 4), RAINBOW[i % 5], children=[arrow()]))
    z += gap + 4
z += 4
pad(1)

# 2. красные барьеры
parts.append(part("Road", (0, y, z + 25), (10, 1, 50), WHITE))
for k in range(1, 6):
    parts.append(part("Kill", (0, y + 1.25, z + k * 8.5), (10, 1.5, 1), RED, NEON))
z += 50
pad(2)

# 3. узкие балки
x = 0
for i, nx in enumerate((0, 4, -4, 0)):
    parts.append(part("Beam", (nx, y, z + 8), (1.6, 1, 14), RAINBOW[(i + 2) % 5], NEON))
    z += 16
z += 2
pad(3)

# 4. исчезающие платформы
for i in range(5):
    parts.append(part("Vanish", (0, y, z + 4 + 3), (6, 1, 6), RAINBOW[(i + 4) % 5],
                      children=[number("Delay", i * 0.9), arrow()]))
    z += 10
z += 4
pad(4)

# 5. движущиеся платформы
for i, (off, period) in enumerate((((7, 0, 0), 5), ((-7, 0, 0), 4.5), ((0, 0, 3), 4), ((8, 0, 0), 5.5))):
    lead = 7 if off[2] else 4
    parts.append(part("Mover", (0, y, z + lead + 4), (8, 1, 8), RAINBOW[(i + 1) % 5],
                      children=[offset(off), number("Period", period), arrow()]))
    z += lead + 8 + (3 if off[2] else 0)
z += 4
pad(5)

# 6. молоты
parts.append(part("Road", (0, y, z + 22), (7, 1, 44), (255, 170, 60)))
for i, (dz, period) in enumerate(((10, 3.2), (22, 2.7), (34, 3.5))):
    pivot = (0, y + 13.7, z + dz)
    values = [item("Vector3Value", "Pivot", vec("Value", pivot)),
              number("Period", period), number("Phase", i * 1.7)]
    parts.append(part("Hammer", (0, y + 2.7, z + dz), (5, 3.6, 3.6), RED, shape=2,
                      collide=False, children=values))
    values = [item("Vector3Value", "Pivot", vec("Value", pivot)),
              number("Period", period), number("Phase", i * 1.7)]
    parts.append(part("Hammer", (0, y + 8.2, z + dz), (0.8, 11, 0.8), (190, 30, 30),
                      collide=False, children=values))
    for side in (-9, 9):
        decor.append(part("Post", (side, y + 7, z + dz), (1, 15, 1), RAINBOW[i + 1], collide=False))
    decor.append(part("Bar", (0, y + 14.3, z + dz), (19, 1, 1), RAINBOW[i + 1], collide=False))
z += 44
pad(6)

# 7. вертушки
parts.append(part("Arena", (0, y, z + 24), (20, 1, 48), WHITE))
for dz, speed in ((14, 1.6), (34, -2.1)):
    parts.append(part("Pole", (0, y + 1.25, z + dz), (1.5, 1.5, 1.5), ORANGE))
    parts.append(part("Spinner", (0, y + 1.6, z + dz), (19, 1, 1), RED, NEON,
                      collide=False, children=[number("Speed", speed)]))
z += 48
pad(7)

# 8. лёд
parts.append(part("Ice", (0, y, z + 27), (8, 1, 54), ICEBLUE, ICE))
for k, x in enumerate((-2, 2, -2, 2, -2)):
    parts.append(part("Kill", (x, y + 1.5, z + 9 + k * 9), (4, 2, 2), RED, NEON))
z += 54
pad(8)

# 9. подъём по лестнице внутри клетки
for cx in (-4, 4):
    for dz in (-3, 5):
        decor.append(part("Cage", (cx, y + 11.5, z + dz), (0.6, 22, 0.6), (40, 150, 255), NEON, collide=False))
for h in range(4, 23, 6):
    for cx in (-4, 4):
        decor.append(part("Cage", (cx, y + h, z + 1), (0.4, 0.4, 8), (90, 200, 255), collide=False))
    decor.append(part("Cage", (0, y + h, z + 5), (8, 0.4, 0.4), (90, 200, 255), collide=False))
parts.append(part("Ladder", (0, y + 10.5, z + 1), (2, 20, 2), ORANGE, cls="TrussPart"))
z += 2
y += 20
parts.append(part("Top", (0, y, z + 4), (8, 1, 8), BLUE))
z += 8
for x in (3, -3, 0):
    parts.append(part("Block", (x, y, z + 5 + 2), (4, 1, 4), RAINBOW[x % 5], children=[arrow()]))
    z += 9
z += 4
pad(9)

# финиш: арка с клетчатым баннером, флагами и звездой
cz = z - 2
for x in (-6.5, 6.5):
    decor.append(part("Arch", (x, y + 6, cz), (1.6, 11, 1.6), (60, 70, 100)))
    decor.append(part("Pole", (x, y + 16.5, cz), (0.3, 5, 0.3), WHITE, collide=False))
    decor.append(part("Flag", (x + 1.4, y + 18, cz), (2.6, 1.8, 0.2), RED, collide=False))
for i in range(14):
    for j in range(3):
        color = WHITE if (i + j) % 2 else (20, 20, 25)
        decor.append(part("Check", (-6.5 + i, y + 11 + j, cz), (1, 1, 1), color))
parts.append(part("Star", (0, y + 17, cz), (1, 1, 1), YELLOW, transparency=1, collide=False))
for i in range(5):  # радужные дорожки на финишной площадке
    decor.append(part("Stripe", (0, y + 0.52, z - 10 + i * 2), (8, 0.1, 1.6), RAINBOW[i], NEON, collide=False))
course_end, top_y = z, y

# вывеска на старте
parts.append(part("Title", (0, 51, 40), (1, 1, 1), WHITE, transparency=1, collide=False))


def cloud(cx, cy, cz, r):
    for dx, k in ((0, 1), (-0.8, 0.7), (0.8, 0.75), (1.5, 0.45), (-1.5, 0.4)):
        d = r * k * 2
        decor.append(part("Cloud", (cx + dx * r, cy + random.uniform(-2, 2), cz + random.uniform(-3, 3)),
                          (d, d, d), WHITE, shape=0, collide=False, transparency=0.15))


for i in range(46):
    side = random.choice((-1, 1))
    cloud(side * random.uniform(75, 210), random.uniform(0, 30),
          random.uniform(-80, course_end + 80), random.uniform(7, 15))


def mountain(cx, cz, base, height):
    layers = 12
    for i in range(layers):
        k = i / layers
        size = base * (1 - k * 0.93)
        color = (245, 250, 255) if k > 0.78 else (70 + i * 4, 130 + i * 3, 110 + i * 4)
        decor.append(part("Mountain", (cx, -120 + height * (k + 0.5 / layers), cz),
                          (size, height / layers + 0.5, size), color, yaw=i * 23))


for i in range(7):
    for side in (-1, 1):
        mountain(side * random.uniform(330, 430), -100 + i * course_end / 5 + random.uniform(-40, 40),
                 random.uniform(120, 180), random.uniform(160, 240))


def ring(cx, cy, cz, radius, color):
    for i in range(20):
        a = i * 18
        decor.append(part("Ring", (cx + radius * math.cos(math.radians(a)), cy,
                                   cz + radius * math.sin(math.radians(a))),
                          (1.2, 1.2, radius * 0.34), color, NEON, yaw=-a, collide=False))


for i in range(9):
    side = -1 if i % 2 else 1
    cx, cy, cz = side * random.uniform(24, 38), random.uniform(48, 66), 30 + i * course_end / 9
    decor.append(part("Cube", (cx, cy, cz), (6, 6, 6), RAINBOW[i % 5], yaw=random.randrange(90), collide=False))
    ring(cx, cy, cz, 7, RAINBOW[(i + 2) % 5])


def script(cls, name, filename):
    with open(os.path.join(HERE, filename), encoding="utf-8") as f:
        src = f.read()
    assert "]]>" not in src
    return item(cls, name, f'<ProtectedString name="Source"><![CDATA[{src}]]></ProtectedString>')


# камера редактора: чтобы при открытии была видна трасса, а не небо
c, sn = 0.906, 0.423
camera = item("Camera", "Camera",
              '<CoordinateFrame name="CFrame"><X>0</X><Y>75</Y><Z>-30</Z>'
              f"<R00>-1</R00><R01>0</R01><R02>0</R02><R10>0</R10><R11>{c}</R11><R12>{sn}</R12>"
              f"<R20>0</R20><R21>{sn}</R21><R22>{-c}</R22></CoordinateFrame>")
camera_ref = camera.split('referent="')[1].split('"')[0]

services = [
    item("Workspace", "Workspace", '<bool name="StreamingEnabled">false</bool>'
         f'<Ref name="CurrentCamera">{camera_ref}</Ref>',
         [camera, item("Folder", "Obby", children=parts),
          item("Folder", "Decor", children=decor)]),
    item("Lighting", "Lighting", children=[item(
        "BloomEffect", "Bloom", '<float name="Intensity">0.35</float>'
        '<float name="Size">20</float><float name="Threshold">1.6</float>')]),
    item("ServerScriptService", "ServerScriptService",
         children=[script("Script", "ObbyServer", "course_server.lua")]),
    item("StarterPlayer", "StarterPlayer", children=[
        item("StarterPlayerScripts", "StarterPlayerScripts",
             children=[script("LocalScript", "ObbyClient", "course_client.lua")])]),
]

if __name__ == "__main__":
    os.makedirs(PLACE, exist_ok=True)
    out = os.path.join(PLACE, "obby-course.rbxlx")
    with open(out, "w", encoding="utf-8") as f:
        f.write('<roblox version="4">' + "".join(services) + "</roblox>")
    print(out, len(parts), "parts")
