import pygame
import numpy as np
import cv2
import random
import time
import math
from picamera2 import Picamera2

pygame.init()

# SCREEN
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
pygame.mouse.set_visible(False)
WIDTH, HEIGHT = screen.get_size()
clock = pygame.time.Clock()

# COLORS
BG_TOP = (12, 24, 40)
BG_BOTTOM = (6, 18, 30)
CARD = (22, 34, 52)
CARD_INNER = (28, 42, 64)
TEXT = (230, 245, 255)
MUTED = (140, 180, 210)
ACCENT = (0, 200, 255)

font_big = pygame.font.SysFont("Arial", 38, bold=True)
font_small = pygame.font.SysFont("Arial", 22)

# CAMERA
picam2 = Picamera2()
picam2.configure(picam2.create_preview_configuration(
    main={"size": (640,480), "format":"XRGB8888"}))
picam2.start()
time.sleep(2)

# DETECTORS
face_cascade = cv2.CascadeClassifier(
    "/usr/share/opencv4/haarcascades/haarcascade_frontalface_default.xml")
smile_cascade = cv2.CascadeClassifier(
    "/usr/share/opencv4/haarcascades/haarcascade_smile.xml")

# EMOJIS
emoji = {}
names = ["idle","wave","happy","thinking","love","cool"]

for n in names:
    emoji[n] = pygame.image.load(f"/home/pi/emojis/{n}.png").convert_alpha()
    emoji[n] = pygame.transform.smoothscale(emoji[n], (140,140))

# STATE
faces = []
frame_skip = 2
frame_count = 0

last_change = time.time()
delay = 4

current_message = "Starting"
current_emoji = emoji["idle"]

person_present = False
conversation_step = 0
last_face_center = None

# GESTURE
prev_hand_x = None
wave_count = 0

# UI FUNCTIONS
def draw_gradient():
    for y in range(HEIGHT):
        r = int(BG_TOP[0] + (BG_BOTTOM[0]-BG_TOP[0]) * y/HEIGHT)
        g = int(BG_TOP[1] + (BG_BOTTOM[1]-BG_TOP[1]) * y/HEIGHT)
        b = int(BG_TOP[2] + (BG_BOTTOM[2]-BG_TOP[2]) * y/HEIGHT)
        pygame.draw.line(screen, (r,g,b), (0,y), (WIDTH,y))

def draw_card(rect):
    pygame.draw.rect(screen, CARD, rect, border_radius=25)
    pygame.draw.rect(screen, CARD_INNER,
        (rect[0]+6, rect[1]+6, rect[2]-12, rect[3]-12), border_radius=20)

# FIXED CAMERA PROCESSING
def enhance(frame):
    frame = np.array(frame[:, :, :3], dtype=np.uint8, copy=True)
    frame = np.ascontiguousarray(frame)
    frame = cv2.GaussianBlur(frame, (3,3), 0)
    frame = cv2.convertScaleAbs(frame, alpha=1.06, beta=6)
    return frame

# BETTER HAND DETECTION
def detect_hand(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
    lower = np.array([0,30,60])
    upper = np.array([20,150,255])
    mask = cv2.inRange(hsv, lower, upper)

    mask = cv2.GaussianBlur(mask, (5,5), 0)

    contours,_ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if contours:
        c = max(contours, key=cv2.contourArea)
        if cv2.contourArea(c) > 2500:
            x,y,w,h = cv2.boundingRect(c)
            return x + w//2
    return None

def rounded_surface(surface, r):
    w,h = surface.get_size()
    mask = pygame.Surface((w,h), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255,255,255), (0,0,w,h), border_radius=r)
    surface.blit(mask, (0,0), special_flags=pygame.BLEND_RGBA_MULT)
    return surface

# MAIN LOOP
running = True

while running:
    draw_gradient()

    margin = 30
    emoji_box = (margin, 40, WIDTH//3, HEIGHT//2)
    cam_box = (WIDTH//3 + 60, 40, WIDTH - (WIDTH//3 + 90), HEIGHT//2)
    text_box = (margin, HEIGHT//2 + 60, WIDTH - 2*margin, HEIGHT//3)

    draw_card(emoji_box)
    draw_card(cam_box)
    draw_card(text_box)

    frame = picam2.capture_array()
    frame = enhance(frame)

    # FACE DETECTION (FAST)
    if frame_count % frame_skip == 0:
        gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
        gray = cv2.equalizeHist(gray)
        faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(25,25))

    frame_count += 1

    smile_detected = False
    face_center = None

    for (x,y,w,h) in faces:
        cv2.rectangle(frame, (x,y), (x+w,y+h), (0,200,255), 2)
        face_center = (x + w//2, y + h//2)

        roi = gray[y:y+h, x:x+w]
        smiles = smile_cascade.detectMultiScale(roi, 1.7, 18)

        if len(smiles) > 0:
            smile_detected = True

    # GESTURE
    hand_x = detect_hand(frame)
    gesture = None

    if hand_x is not None:
        if prev_hand_x is not None and abs(hand_x - prev_hand_x) > 35:
            wave_count += 1

        prev_hand_x = hand_x

        if wave_count > 3:
            gesture = "wave"
            wave_count = 0
    else:
        prev_hand_x = None

    # CAMERA DRAW
    frame = np.rot90(frame)
    frame = np.ascontiguousarray(frame)
    surf = pygame.surfarray.make_surface(frame)
    surf = pygame.transform.smoothscale(surf, (cam_box[2]-20, cam_box[3]-20))
    surf = rounded_surface(surf, 20)
    screen.blit(surf, (cam_box[0]+10, cam_box[1]+10))

    # AI LOGIC
    now = time.time()

    if now - last_change > delay:

        if gesture == "wave":
            current_message = "Hey! I saw your wave"
            current_emoji = emoji["wave"]
            delay = 4

        elif len(faces) > 0:

            if smile_detected:
                current_message = "Your smile looks so good"
                current_emoji = emoji["happy"]

            elif not person_present:
                current_message = "Hey! Nice to see you"
                current_emoji = emoji["wave"]
                person_present = True

            else:
                current_message = random.choice([
                    "You look confident today",
                    "Your outfit looks good",
                    "How is your day going",
                    "Nice presence"
                ])
                current_emoji = random.choice([emoji["cool"], emoji["love"]])

            delay = random.randint(5,8)

        else:
            person_present = False
            current_message = random.choice([
                "Scanning...",
                "Looking around...",
                "Waiting..."
            ])
            current_emoji = random.choice([emoji["idle"], emoji["thinking"]])
            delay = random.randint(6,10)

        last_change = now

    # EMOJI TRACKING
    cx = emoji_box[0] + emoji_box[2]//2
    cy = emoji_box[1] + emoji_box[3]//2

    offset_x, offset_y = 0, 0

    if face_center:
        offset_x = int((face_center[0] - 320) * 0.05)
        offset_y = int((face_center[1] - 240) * 0.05)

    pygame.draw.circle(screen, ACCENT, (cx,cy), 80, 2)
    screen.blit(current_emoji, (cx-70 + offset_x, cy-70 + offset_y))

    txt = font_big.render(current_message, True, TEXT)
    screen.blit(txt, (text_box[0]+20, text_box[1]+40))

    status = "ACTIVE" if len(faces)>0 else "IDLE"
    st = font_small.render(status, True, MUTED)
    screen.blit(st, (text_box[0]+text_box[2]-100, text_box[1]+10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.update()
    clock.tick(22)

pygame.quit()


