import pygame
import random
import math

pygame.init()
W, H = 800, 600
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("GTA 2D: Random City & Car Physics")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 32)
big_font = pygame.font.Font(None, 56)

MAP = 2200
colors = [(210, 45, 45), (45, 130, 230), (230, 185, 35), (235, 235, 240), (155, 65, 200), (45, 180, 110)]
b_palettes = [
    ((85, 90, 100), (110, 115, 125)),  # Офисное здание
    ((120, 80, 70), (145, 100, 85)),   # Кирпичный дом
    ((70, 95, 115), (90, 120, 145)),   # Стеклянный небоскрёб
    ((105, 100, 85), (130, 125, 105))  # Промзона
]

def generate_city():
    city_blocks = []
    for gx in range(140, MAP - 380, 500):
        for gy in range(140, MAP - 380, 500):
            kind = random.choice(["single", "split_h", "split_v", "park"])
            pal = random.choice(b_palettes)
            if kind == "single":
                w = random.randint(310, 370)
                h = random.randint(310, 370)
                city_blocks.append({"rect": pygame.Rect(gx, gy, w, h), "kind": "building", "pal": pal, "ac": random.randint(1, 3)})
            elif kind == "split_h":
                h1 = random.randint(140, 170)
                city_blocks.append({"rect": pygame.Rect(gx, gy, 360, h1), "kind": "building", "pal": pal, "ac": 2})
                city_blocks.append({"rect": pygame.Rect(gx, gy + h1 + 35, 360, 360 - h1 - 35), "kind": "building", "pal": random.choice(b_palettes), "ac": 1})
            elif kind == "split_v":
                w1 = random.randint(140, 170)
                city_blocks.append({"rect": pygame.Rect(gx, gy, w1, 360), "kind": "building", "pal": pal, "ac": 1})
                city_blocks.append({"rect": pygame.Rect(gx + w1 + 35, gy, 360 - w1 - 35, 360), "kind": "building", "pal": random.choice(b_palettes), "ac": 2})
            else:
                trees = [(gx + random.randint(40, 320), gy + random.randint(40, 320), random.randint(16, 26)) for _ in range(7)]
                city_blocks.append({"rect": pygame.Rect(gx, gy, 360, 360), "kind": "park", "trees": trees})
    return city_blocks

def is_wall_hit(rect, city_blocks):
    for b in city_blocks:
        if b["kind"] == "building" and rect.colliderect(b["rect"]):
            return True
    return False

def find_road_spot(city_blocks, near_x=None, near_y=None):
    for _ in range(80):
        if near_x is not None and near_y is not None:
            ang = random.uniform(0, 6.28)
            dist = random.uniform(350, 750)
            cx = max(60.0, min(MAP - 60.0, near_x + math.cos(ang) * dist))
            cy = max(60.0, min(MAP - 60.0, near_y + math.sin(ang) * dist))
        else:
            cx = float(random.randint(80, MAP - 80))
            cy = float(random.randint(80, MAP - 80))
        if not is_wall_hit(pygame.Rect(int(cx - 28), int(cy - 28), 56, 56), city_blocks):
            return cx, cy
    return 80.0, 80.0

def spawn_all_cars(city_blocks, count=18):
    new_cars = []
    for _ in range(count):
        cx, cy = find_road_spot(city_blocks)
        new_cars.append({
            "x": cx, "y": cy,
            "a": float(random.choice([0, 90, 180, 270])),
            "s": 0.0,
            "c": random.choice(colors),
            "cop": False
        })
    return new_cars

def resolve_car_collisions(all_vehicles, city_blocks):
    n = len(all_vehicles)
    for i in range(n):
        for j in range(i + 1, n):
            v1, v2 = all_vehicles[i], all_vehicles[j]
            dx = v2["x"] - v1["x"]
            dy = v2["y"] - v1["y"]
            dist = math.hypot(dx, dy)
            min_dist = 38.0
            if 0 < dist < min_dist:
                overlap = (min_dist - dist) * 0.5
                nx, ny = dx / dist, dy / dist

                v1["x"] -= nx * overlap
                if is_wall_hit(pygame.Rect(int(v1["x"] - 20), int(v1["y"] - 20), 40, 40), city_blocks):
                    v1["x"] += nx * overlap
                v1["y"] -= ny * overlap
                if is_wall_hit(pygame.Rect(int(v1["x"] - 20), int(v1["y"] - 20), 40, 40), city_blocks):
                    v1["y"] += ny * overlap

                v2["x"] += nx * overlap
                if is_wall_hit(pygame.Rect(int(v2["x"] - 20), int(v2["y"] - 20), 40, 40), city_blocks):
                    v2["x"] -= nx * overlap
                v2["y"] += ny * overlap
                if is_wall_hit(pygame.Rect(int(v2["x"] - 20), int(v2["y"] - 20), 40, 40), city_blocks):
                    v2["y"] -= ny * overlap

                v1["s"] *= 0.85
                v2["s"] *= 0.85

def draw_detailed_car(surface, v, cam_x, cam_y, frame):
    surf = pygame.Surface((62, 36), pygame.SRCALPHA)
    body_c = v["c"]
    roof_c = (min(255, body_c[0] + 25), min(255, body_c[1] + 25), min(255, body_c[2] + 25))

    pygame.draw.rect(surf, (15, 15, 18, 130), (4, 6, 54, 28), border_radius=8)
    for wx, wy in [(12, 2), (42, 2), (12, 30), (42, 30)]:
        pygame.draw.rect(surf, (15, 15, 15), (wx, wy, 10, 4), border_radius=2)

    pygame.draw.rect(surf, body_c, (5, 5, 52, 26), border_radius=7)
    pygame.draw.rect(surf, (20, 20, 20), (5, 5, 52, 26), width=1, border_radius=7)

    pygame.draw.polygon(surf, (30, 45, 60), [(35, 8), (43, 10), (43, 26), (35, 28)])
    pygame.draw.polygon(surf, (30, 45, 60), [(16, 9), (11, 10), (11, 26), (16, 27)])

    if v["cop"]:
        pygame.draw.rect(surf, (245, 245, 245), (18, 5, 20, 26))
        pygame.draw.rect(surf, (230, 230, 235), (17, 9, 18, 18), border_radius=4)
        c1 = (255, 30, 30) if (frame // 8) % 2 == 0 else (30, 120, 255)
        c2 = (30, 120, 255) if (frame // 8) % 2 == 0 else (255, 30, 30)
        pygame.draw.rect(surf, c1, (24, 10, 4, 8), border_radius=1)
        pygame.draw.rect(surf, c2, (24, 18, 4, 8), border_radius=1)
    else:
        pygame.draw.rect(surf, roof_c, (17, 9, 18, 18), border_radius=4)

    pygame.draw.rect(surf, (255, 250, 180), (54, 7, 3, 5), border_radius=1)
    pygame.draw.rect(surf, (255, 250, 180), (54, 24, 3, 5), border_radius=1)
    pygame.draw.rect(surf, (220, 20, 20), (5, 7, 2, 5))
    pygame.draw.rect(surf, (220, 20, 20), (5, 24, 2, 5))

    rot = pygame.transform.rotate(surf, -v["a"])
    surface.blit(rot, rot.get_rect(center=(int(v["x"] - cam_x), int(v["y"] - cam_y))))

def reset_game():
    city_blocks = generate_city()
    return 80.0, 80.0, 0.0, None, 0, 0, False, city_blocks, spawn_all_cars(city_blocks, 18), [], 0

px, py, p_angle, my_car, wanted, money, busted, blocks, cars, cops, cop_timer = reset_game()

run = True
frame = 0
while run:
    frame += 1
    keys = pygame.key.get_pressed()
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            run = False
        if e.type == pygame.KEYDOWN:
            if busted and e.key == pygame.K_r:
                px, py, p_angle, my_car, wanted, money, busted, blocks, cars, cops, cop_timer = reset_game()

            elif not busted and e.key in (pygame.K_f, pygame.K_e):
                if my_car:
                    rad = math.radians(my_car["a"] + 90)
                    px = my_car["x"] + math.cos(rad) * 32
                    py = my_car["y"] + math.sin(rad) * 32
                    p_angle = my_car["a"]
                    my_car = None
                else:
                    for v in cars + cops:
                        if math.hypot(px - v["x"], py - v["y"]) < 55:
                            my_car = v
                            money += 100
                            wanted = min(5, max(1, wanted + (2 if v["cop"] else 1)))
                            if v in cops:
                                cops.remove(v)
                                cars.append(v)
                            break

    if not busted:
        if not my_car:
            dx = (keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])
            dy = (keys[pygame.K_s] or keys[pygame.K_DOWN]) - (keys[pygame.K_w] or keys[pygame.K_UP])
            if dx != 0 or dy != 0:
                p_angle = math.degrees(math.atan2(dy, dx))
            nx = max(20.0, min(MAP - 20.0, px + dx * 4))
            ny = max(20.0, min(MAP - 20.0, py + dy * 4))
            if not is_wall_hit(pygame.Rect(int(nx - 12), int(py - 12), 24, 24), blocks):
                px = nx
            if not is_wall_hit(pygame.Rect(int(px - 12), int(ny - 12), 24, 24), blocks):
                py = ny
        else:
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                my_car["s"] = min(8.8, my_car["s"] + 0.25)
            elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
                my_car["s"] = max(-3.5, my_car["s"] - 0.3)
            else:
                my_car["s"] *= 0.96

            if abs(my_car["s"]) > 0.3:
                turn = 3.8 * (1 if my_car["s"] > 0 else -1)
                my_car["a"] += turn * ((keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT]))

            rad = math.radians(my_car["a"])
            vx, vy = math.cos(rad) * my_car["s"], math.sin(rad) * my_car["s"]
            my_car["x"] = max(30.0, min(MAP - 30.0, my_car["x"] + vx))
            if is_wall_hit(pygame.Rect(int(my_car["x"] - 20), int(my_car["y"] - 20), 40, 40), blocks):
                my_car["x"] -= vx
                my_car["s"] *= -0.4
            my_car["y"] = max(30.0, min(MAP - 30.0, my_car["y"] + vy))
            if is_wall_hit(pygame.Rect(int(my_car["x"] - 20), int(my_car["y"] - 20), 40, 40), blocks):
                my_car["y"] -= vy
                my_car["s"] *= -0.4
            px, py = my_car["x"], my_car["y"]

        if wanted > 0:
            cop_timer += 1
            if cop_timer > 160 and len(cops) < wanted * 2:
                cop_timer = 0
                cx, cy = find_road_spot(blocks, px, py)
                cops.append({"x": cx, "y": cy, "a": 0.0, "s": 5.5 + wanted * 0.4, "c": (25, 25, 30), "cop": True})

        for cop in cops:
            cop["a"] = math.degrees(math.atan2(py - cop["y"], px - cop["x"]))
