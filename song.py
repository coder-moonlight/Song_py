"""Put your song.mp3 beside this file and it plays with the scenes.
Dots gather into ASCII scenes. Keep scene01.png ... scene12.png beside this file.
Run:   python ascii_story.py          (SPACE pause, ESC exit)
Video: python ascii_story.py video    (needs ffmpeg)
"""
import math, os, random, subprocess, sys
if "video" in sys.argv:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
import numpy as np
import pygame

W, H, FPS = 1280, 720, 30
CW, CH = 4, 7                      # size of one character cell
COLS, ROWS = W // CW, H // CH
RAMP = " .:-=+*#%@"
# picture numbers in the order of the song's first verse and chorus
ORDER = [1, 4, 8, 2, 7, 5, 10, 3, 11, 9, 6, 12]
CAPTIONS = ["hustler", "loser", "lies", "danger", "stay away", "warning",
            "bad boy", "not smart", "in love", "physical", "do not cry", "love the guy"]
HERE = os.path.dirname(os.path.abspath(__file__))

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("CRIMINAL | ASCII")
font = pygame.font.SysFont("consolas,dejavusansmono", 7, bold=True)
cache = {}


def glyph(ch, color):
    if (ch, color) not in cache:
        cache[ch, color] = font.render(ch, True, color)
    return cache[ch, color]


def load(n):
    """Return the ASCII picture, plus a position and colour for each dot."""
    img = pygame.image.load(os.path.join(HERE, f"scene{n:02d}.png")).convert()
    small = pygame.transform.smoothscale(img, (COLS, ROWS))
    art = pygame.Surface((W, H))
    art.fill((5, 0, 7))
    for y in range(ROWS):
        for x in range(COLS):
            r, g, b, _ = small.get_at((x, y))
            light = (0.3 * r + 0.59 * g + 0.11 * b) / 255
            ch = RAMP[min(9, int(light ** 0.6 * 10))]
            if ch != " ":
                color = tuple(min(255, int(v * 1.5) + 12) // 12 * 12 for v in (r, g, b))
                art.blit(glyph(ch, color), (x * CW, y * CH))
    # dots are sampled from the bright parts of the picture
    pixels = pygame.surfarray.array3d(art)
    xs, ys = np.nonzero(pixels.sum(axis=2) > 90)
    pick = rng.choice(len(xs), DOTS)
    pos = np.stack([xs[pick], ys[pick]], axis=1).astype(float)
    return art, pos, pixels[xs[pick], ys[pick]]


print("Preparing scenes...")
rng = np.random.default_rng(7)
DOTS = 22000
scenes = [load(n) for n in ORDER]
delay = rng.random(DOTS) * 0.35
embers = rng.uniform((0, 0), (W, H), (90, 2))


SONG = os.path.join(HERE, "song.mp3")
LYRICS = os.path.join(HERE, "lyrics.txt")
caption_font = pygame.font.SysFont("georgia", 34, italic=True, bold=True)


def read_lyrics():
    """lyrics.txt: one line per scene, written as  seconds | words"""
    if not os.path.exists(LYRICS):
        write_lyrics([i * 4.5 for i in range(12)], CAPTIONS)
    rows = [l.split("|", 1) for l in open(LYRICS, encoding="utf-8") if "|" in l]
    if len(rows) != 12:
        sys.exit("lyrics.txt needs exactly 12 lines: seconds | words")
    return [float(a) for a, _ in rows], [b.strip() for _, b in rows]


def write_lyrics(times, words):
    with open(LYRICS, "w", encoding="utf-8") as f:
        f.writelines(f"{t:.2f} | {w}\n" for t, w in zip(times, words))


starts, words = read_lyrics()
TOTAL = starts[-1] + 8


def origin(style, target):
    """Where the dots come from: a different pattern for each scene."""
    x, y = target[:, 0], target[:, 1]
    cx, cy = W / 2, H / 2
    ang = np.arctan2(y - cy, x - cx)
    dist = np.hypot(x - cx, y - cy)
    r = rng.random(DOTS)
    pick = lambda a, b: np.stack([a, b], axis=1)
    if style == 0:   # scattered cloud
        return rng.uniform((0, 0), (W, H), (DOTS, 2))
    if style == 1:   # digital rain from above
        return pick(x, y - H - r * H * 0.5)
    if style == 2:   # sweep in from the left
        return pick(x - W - r * 250, y)
    if style == 3:   # blinds from both sides
        return pick(x + np.where((y // 30) % 2 == 0, -W, W), y)
    if style == 4:   # spiral
        return pick(cx + np.cos(ang + 4) * dist * 2, cy + np.sin(ang + 4) * dist * 2)
    if style == 5:   # burst from the centre
        return pick(cx + r * 8, cy + r * 8)
    if style == 6:   # rising from the floor
        return pick(x + np.sin(y * 0.05) * 80, y + H + r * 200)
    if style == 7:   # slanted storm
        return pick(cx + (x - cx) * 0.1, y)
    if style == 8:   # closing rings
        return pick(cx + np.cos(ang) * 900, cy + np.sin(ang) * 900)
    if style == 9:   # vertical columns
        return pick(x, np.where((x // 40) % 2 == 0, -r * H, H + r * H))
    if style == 10:  # petals opening
        petal = 120 * np.abs(np.sin(ang * 3))
        return pick(cx + np.cos(ang + 1.5) * petal, cy + np.sin(ang + 1.5) * petal)
    a = r * math.tau  # heart
    return pick(cx + 17 * 16 * np.sin(a) ** 3,
                cy - 17 * (13 * np.cos(a) - 5 * np.cos(2 * a) - 2 * np.cos(3 * a) - np.cos(4 * a)))


origins = [origin(i, scenes[i][1]) for i in range(12)]
RAIN = {n: pygame.transform.smoothscale(
            pygame.image.load(os.path.join(HERE, f"scene{n:02d}.png")).convert(), (COLS, ROWS))
        for n in (2, 7, 11)}


def timing(style, target):
    """Which dots arrive first, and how their path bends."""
    x, y = target[:, 0] / W, target[:, 1] / H
    dist = np.hypot(x - 0.5, y - 0.5) / 0.71
    order = [rng.random(DOTS), y, x, dist, (np.arctan2(y - 0.5, x - 0.5) / math.tau) % 1,
             1 - dist, 1 - y, (x + y) / 2, rng.random(DOTS), np.abs(x - 0.5) * 2,
             ((x * 8).astype(int) % 2) * 0.6 + y * 0.4, dist][style]
    bend = [(0, 60), (40, 0), (0, -120), (90, 90), (-140, 0), (0, 0),
            (70, 0), (0, 0), (120, -80), (0, 100), (0, 0), (-60, -60)][style]
    wave = np.stack([np.sin(y * 9), np.cos(x * 9)], axis=1) * bend
    return order * 0.35 + rng.random(DOTS) * 0.03, wave


timings = [timing(i, scenes[i][1]) for i in range(12)]


def moving(art, p, i, t):
    """Each scene has its own camera move."""
    art = rainy(art, i, t)
    zoom, dx, dy, angle = 1.08, 0, 0, 0
    kind = i % 6
    if kind == 0:
        zoom = 1.02 + 0.12 * p                      # push in
    elif kind == 1:
        dx = (p - 0.5) * 80                         # slide
    elif kind == 2:
        zoom, angle = 1.1, (p - 0.5) * 3            # slow tilt
    elif kind == 3:
        zoom = 1.15 - 0.12 * p                      # pull back
    elif kind == 4:
        dy = (0.5 - p) * 50                         # crane up
    else:
        zoom = 1.06 + 0.035 * max(0, math.sin(t * 5.5)) ** 6   # heartbeat
    big = pygame.transform.rotozoom(art, angle, zoom)
    screen.blit(big, big.get_rect(center=(W / 2 + dx, H / 2 + dy)))


def rainy(art, i, t):
    """Rain drawn with ASCII characters, tinted by the picture behind it."""
    if ORDER[i] not in RAIN:
        return art
    frame, tint = art.copy(), RAIN[ORDER[i]]
    for n in range(230):
        col = (n * 73) % COLS
        head = int(n * 41 + t * (20 + n % 5 * 3)) % ROWS
        for k, ch in enumerate("|:."):
            row = head - k
            if row >= 0:
                r, g, b, _ = tint.get_at((col, row))
                color = tuple(min(255, v + 85 - k * 25) // 24 * 24 for v in (r, g, b))
                frame.blit(glyph(ch, color), (col * CW, row * CH))
    return frame


def weather(i, t):
    for n, (x, y) in enumerate(embers):             # sparks, or hearts at the end
        px, py = (x + 20 * math.sin(t + n)) % W, (y - t * (20 + n % 6 * 12)) % H
        if i == 11 and n % 3 == 0:
            screen.blit(glyph("\u2665", (255, 50, 80)), (px, py))
        else:
            screen.fill((255, 70, 70), (px, py, 2, 2))


def draw(t):
    i = max([n for n in range(12) if starts[n] <= t] or [0])
    begin = starts[i] if i else 0
    age = max(0, t - begin)
    length = (starts[i + 1] if i < 11 else TOTAL) - begin
    gather = max(0.3, min(1.6, length * 0.4))
    art, target, colors = scenes[i]
    screen.fill((5, 0, 7))
    if age < gather:
        delay, wave = timings[i]
        p = np.clip((age / gather - delay) / 0.6, 0, 1)[:, None]
        e = p * p * (3 - 2 * p)
        pos = origins[i] + (target - origins[i]) * e + wave * np.sin(np.pi * p)
        seen = (pos[:, 0] >= 0) & (pos[:, 0] < W - 2) & (pos[:, 1] >= 0) & (pos[:, 1] < H - 2)
        at, col = pos[seen].astype(int), colors[seen]
        px = pygame.surfarray.pixels3d(screen)
        for ox in (0, 1):
            for oy in (0, 1):
                px[at[:, 0] + ox, at[:, 1] + oy] = col
        del px
        fade = (age / gather - 0.65) / 0.35
        if fade > 0:
            dots = screen.copy()
            moving(art, age / length, i, t)
            dots.set_alpha(int(255 * (1 - min(1, fade))))
            screen.blit(dots, (0, 0))
    else:
        moving(art, age / length, i, t)
    weather(i, t)


def start_music(at=0):
    if not os.path.exists(SONG):
        return False
    pygame.mixer.music.load(SONG)
    pygame.mixer.music.play(start=at)
    return True


if "video" in sys.argv:
    out = os.path.join(HERE, "ascii_video.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if os.path.exists(SONG):
        cmd += ["-i", SONG, "-c:a", "aac", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p", out]
    pipe = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(int(TOTAL * FPS)):
        draw(n / FPS)
        pipe.stdin.write(pygame.image.tobytes(screen, "RGB"))
    pipe.stdin.close()
    pipe.wait()
    sys.exit()

# "sync" mode: press ENTER each time the next line starts in the song
sync = "sync" in sys.argv
marks = []
clock, t, paused = pygame.time.Clock(), 0.0, False
has_music = start_music()
if not has_music:
    print("No song.mp3 found in", HERE, "- playing without sound")
while True:
    dt = clock.tick(FPS) / 1000
    for event in pygame.event.get():
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            sys.exit()
        if event.type != pygame.KEYDOWN:
            continue
        if event.key == pygame.K_SPACE and not sync:
            paused = not paused
            if has_music:
                (pygame.mixer.music.pause if paused else pygame.mixer.music.unpause)()
        elif event.key == pygame.K_RETURN and sync:
            marks.append(t)
            if len(marks) == 12:
                write_lyrics(marks, words)
                print("Saved your timing to lyrics.txt")
                sys.exit()
    if not paused:
        t += dt
    if sync:                                        # show the line you just marked
        n = len(marks) - 1
        draw(starts[max(n, 0)] + (t - marks[n] if marks else 0) * 0.5 + 1.5)
    else:
        if t >= TOTAL:
            t = 0.0
            has_music = start_music()
        draw(t)
    pygame.display.flip()
