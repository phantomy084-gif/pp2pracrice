import pygame
import random
import sys

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Practice 10: Racer, Snake and Paint")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont(None, 32)
BIG_FONT = pygame.font.SysFont(None, 48)
WHITE, BLACK = (255,255,255), (0,0,0)
RED, GREEN, BLUE, YELLOW = (220,50,50), (40,180,60), (50,100,220), (240,220,30)
GRAY, DARK = (100,100,100), (30,30,30)

def draw_text(surface, text, x, y, color=WHITE, font=FONT):
    surface.blit(font.render(text, True, color), (x,y))

def wait_for_key():
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                waiting = False
        clock.tick(30)

def menu():
    while True:
        screen.fill(DARK)
        draw_text(screen, "Practice 10", 300, 100, YELLOW, BIG_FONT)
        draw_text(screen, "1 - Racer", 320, 210)
        draw_text(screen, "2 - Snake", 320, 260)
        draw_text(screen, "3 - Paint", 320, 310)
        draw_text(screen, "ESC - Quit", 320, 370)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: return "racer"
                if event.key == pygame.K_2: return "snake"
                if event.key == pygame.K_3: return "paint"
                if event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()

# RACER: collect coins and avoid obstacles.
def racer():
    road_left, road_width = 220, 360
    pw, ph, px, py = 45, 75, WIDTH//2-22, HEIGHT-105
    obstacles, coins = [], []
    obstacle_timer = coin_timer = line_offset = coin_count = 0
    running = True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: running = False
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: px -= 6
        if keys[pygame.K_RIGHT]: px += 6
        px = max(road_left+10, min(px, road_left+road_width-pw-10))
        obstacle_timer += 1; coin_timer += 1
        if obstacle_timer >= 55:
            obstacle_timer = 0
            obstacles.append(pygame.Rect(random.randint(road_left+20,road_left+road_width-60),-80,50,70))
        if coin_timer >= 40:
            coin_timer = 0
            coins.append(pygame.Rect(random.randint(road_left+25,road_left+road_width-25),-30,25,25))
        line_offset = (line_offset+8)%80
        for obj in obstacles: obj.y += 7
        for coin in coins: coin.y += 7
        obstacles = [o for o in obstacles if o.y < HEIGHT]
        coins = [c for c in coins if c.y < HEIGHT]
        player = pygame.Rect(px,py,pw,ph)
        if any(player.colliderect(o) for o in obstacles):
            screen.fill(DARK); draw_text(screen,"Racer game over!",270,230,RED,BIG_FONT)
            draw_text(screen,f"Coins collected: {coin_count}",280,290)
            draw_text(screen,"Press any key to return",250,360); pygame.display.flip(); wait_for_key(); return
        collected = [c for c in coins if player.colliderect(c)]
        coin_count += len(collected); coins = [c for c in coins if c not in collected]
        screen.fill(GREEN); pygame.draw.rect(screen,GRAY,(road_left,0,road_width,HEIGHT))
        pygame.draw.rect(screen,WHITE,(road_left,0,5,HEIGHT)); pygame.draw.rect(screen,WHITE,(road_left+road_width-5,0,5,HEIGHT))
        for y in range(-80,HEIGHT,80): pygame.draw.rect(screen,YELLOW,(WIDTH//2-5,y+line_offset,10,40))
        pygame.draw.rect(screen,BLUE,player,border_radius=8); pygame.draw.rect(screen,WHITE,(px+8,py+12,29,18))
        for o in obstacles: pygame.draw.rect(screen,RED,o,border_radius=8)
        for c in coins: pygame.draw.circle(screen,YELLOW,c.center,12); pygame.draw.circle(screen,WHITE,c.center,5)
        draw_text(screen,f"Coins: {coin_count}",WIDTH-150,15); draw_text(screen,"ESC: menu",20,15)
        pygame.display.flip()

# SNAKE: wall/body collision, safe food positions, score, levels and speed.
def snake():
    cell=20; cols,rows=WIDTH//cell,HEIGHT//cell
    body=[(cols//2,rows//2),(cols//2-1,rows//2)]
    direction=(1,0); next_dir=direction; score=0; level=1; speed=8
    def spawn_food():
        free=[(x,y) for x in range(cols) for y in range(rows) if (x,y) not in body]
        return random.choice(free) if free else None
    food=spawn_food(); running=True; ended=False
    while running:
        clock.tick(speed)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit(); sys.exit()
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                if event.key==pygame.K_UP and direction!=(0,1): next_dir=(0,-1)
                elif event.key==pygame.K_DOWN and direction!=(0,-1): next_dir=(0,1)
                elif event.key==pygame.K_LEFT and direction!=(1,0): next_dir=(-1,0)
                elif event.key==pygame.K_RIGHT and direction!=(-1,0): next_dir=(1,0)
        if not running: break
        direction=next_dir; hx,hy=body[0]; new=(hx+direction[0],hy+direction[1])
        wall=not(0<=new[0]<cols and 0<=new[1]<rows)
        grow=new==food; check_body=body if grow else body[:-1]
        if wall or new in check_body: ended=True; break
        body.insert(0,new)
        if grow:
            score+=1; new_level=score//4+1
            if new_level>level: level=new_level; speed+=2
            food=spawn_food()
            if food is None: ended=True; break
        else: body.pop()
        screen.fill(BLACK)
        if food: pygame.draw.rect(screen,RED,(food[0]*cell,food[1]*cell,cell,cell))
        for i,s in enumerate(body): pygame.draw.rect(screen,GREEN if i==0 else (30,140,40),(s[0]*cell,s[1]*cell,cell-1,cell-1))
        draw_text(screen,f"Score: {score}   Level: {level}",10,10); draw_text(screen,"ESC: menu",WIDTH-160,10)
        pygame.display.flip()
    if ended:
        screen.fill(DARK); draw_text(screen,"Snake game over!",270,220,RED,BIG_FONT)
        draw_text(screen,f"Score: {score}   Level: {level}",280,280)
        draw_text(screen,"Press any key to return",250,360); pygame.display.flip(); wait_for_key()

# PAINT: freehand, rectangle, circle, eraser, palette; save with S.
def make_rect(a,b):
    return pygame.Rect(min(a[0],b[0]),min(a[1],b[1]),abs(a[0]-b[0]),abs(a[1]-b[1]))
def distance(a,b): return ((a[0]-b[0])**2+(a[1]-b[1])**2)**0.5
def paint():
    toolbar=70; canvas=pygame.Rect(0,toolbar,WIDTH,HEIGHT-toolbar)
    palette=[BLACK,RED,GREEN,BLUE,YELLOW,(255,140,0),(160,50,180),WHITE]
    color=BLACK; tool="pencil"; size=5; drawing=False; start=last=preview=None
    surface=pygame.Surface((WIDTH,HEIGHT-toolbar)); surface.fill(WHITE); running=True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type==pygame.QUIT: pygame.quit(); sys.exit()
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: running=False
                if event.key==pygame.K_1: tool="pencil"
                if event.key==pygame.K_2: tool="rectangle"
                if event.key==pygame.K_3: tool="circle"
                if event.key==pygame.K_4: tool="eraser"
                if event.key==pygame.K_s: pygame.image.save(surface,"paint_canvas.png")
                if event.key in (pygame.K_PLUS,pygame.K_EQUALS): size=min(30,size+2)
                if event.key==pygame.K_MINUS: size=max(1,size-2)
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                mx,my=event.pos
                if my<toolbar:
                    for i,c in enumerate(palette):
                        sw=pygame.Rect(10+i*55,10,40,40)
                        if sw.collidepoint(mx,my): color=c
                elif canvas.collidepoint(mx,my):
                    drawing=True; start=(mx,my-toolbar); last=start; preview=None
            if event.type==pygame.MOUSEBUTTONUP and event.button==1 and drawing:
                mx,my=event.pos; end=(mx,my-toolbar)
                if tool=="rectangle": pygame.draw.rect(surface,color,make_rect(start,end),size)
                elif tool=="circle": pygame.draw.circle(surface,color,start,int(distance(start,end)),size)
                drawing=False; start=last=preview=None
            if event.type==pygame.MOUSEMOTION and drawing:
                mx,my=event.pos
                if my>=toolbar:
                    pos=(mx,my-toolbar)
                    if tool in ("pencil","eraser"):
                        drawcol=WHITE if tool=="eraser" else color
                        pygame.draw.line(surface,drawcol,last,pos,size); pygame.draw.circle(surface,drawcol,pos,max(1,size//2)); last=pos
                    else: preview=(start,pos)
        screen.fill((210,210,210))
        for i,c in enumerate(palette):
            sw=pygame.Rect(10+i*55,10,40,40); pygame.draw.rect(screen,c,sw); pygame.draw.rect(screen,BLACK,sw,2)
        draw_text(screen,"1 Pencil  2 Rect  3 Circle  4 Eraser  S Save  +/- Size",10,48,BLACK,pygame.font.SysFont(None,24))
        screen.blit(surface,(0,toolbar))
        if preview:
            p1,p2=preview; a=(p1[0],p1[1]+toolbar); b=(p2[0],p2[1]+toolbar)
            if tool=="rectangle": pygame.draw.rect(screen,color,make_rect(a,b),size)
            elif tool=="circle": pygame.draw.circle(screen,color,a,int(distance(p1,p2)),size)
        pygame.display.flip()

# Main loop: choose one of the three programs from the menu.
while True:
    choice=menu()
    if choice=="racer": racer()
    elif choice=="snake": snake()
    elif choice=="paint": paint()
