define config.name = "Olympus - Training Grounds"
define config.version = "1.5"
define config.screen_width = 1600
define config.screen_height = 900
define config.rollback_enabled = False
define config.autosave_on_quit = False
define config.has_quicksave = False
define config.developer = False
define build.name = "Olympus"

init python:
    import math
    import pygame
    from arena import Arena, HEROES, POWERS, POWER_ICONS, PROJECTILES, STAGES, TARGET, FORMS, FINISHERS, SIGNATURES, DIVINE_TIME
    from arena import SCENES, ORIGINS, WEAPONS, MAX_HP, DIVINE_HP, VICTORY_TIME
    from pads import BUTTONS, inputs, read_pads

    build.classify("web/**", None)
    build.classify("test_arena.py", None)
    build.classify("Art.md", None)
    build.classify("README.md", None)
    build.classify("Preview*.png", None)
    build.classify("**/__pycache__/**", None)
    config.keymap["game_menu"] = []
    config.keymap["screenshot"] = []
    config.pad_bindings = {}
    config.keymap["accessibility"] = ["alt_K_a"]

    class TrainingGrounds(renpy.Displayable):
        def __init__(self):
            super().__init__()
            self.match = Arena()
            self.guide = None
            self.guide_side = 0
            self.setup = True
            self.first = self.inspect = 0
            self.stage_pick = None
            self.gear = [False,False]
            self.rival, self.choice = 1, "ai"
            self.ready = 0
            self.last = None
            self.time = self.frames = self.fps = 0
            self.slow = self.paused = self.muted = False
            self.keys = set()
            self.pad_ids = [None, None]
            self.pad_down = [set(), set()]
            self.focused = True
            self.pointer = self.hover = ""
            self.art = {}
            self.words = {}
            self.buttons = []
            self.second = {
                pygame.K_DOWN:"p2_near", pygame.K_i:"p2_step", pygame.K_u:"p2_duck",
                pygame.K_o:"p2_jump", pygame.K_h:"p2_kick",
                pygame.K_LEFT:"p2_left", pygame.K_RIGHT:"p2_right", pygame.K_UP:"p2_far",
                pygame.K_j:"p2_strike", pygame.K_k:"p2_power", pygame.K_l:"p2_dash"}
            self.controls = {
                pygame.K_s:"near", pygame.K_DOWN:"near", pygame.K_x:"duck", pygame.K_c:"step",
                pygame.K_a:"left", pygame.K_LEFT:"left", pygame.K_d:"right", pygame.K_RIGHT:"right",
                pygame.K_SPACE:"jump", pygame.K_w:"far", pygame.K_UP:"far",
                pygame.K_n:"item", pygame.K_PERIOD:"p2_item",
                pygame.K_y:"thor", pygame.K_u:"anubis",
                pygame.K_LEFTBRACKET:"pick7", pygame.K_RIGHTBRACKET:"pick8",
                pygame.K_f:"kick", pygame.K_g:"guide", pygame.K_z:"shiva", pygame.K_b:"pick6",
                pygame.K_q:"strike", pygame.K_e:"power", pygame.K_LSHIFT:"dash", pygame.K_RSHIFT:"dash",
                pygame.K_1:"athena", pygame.K_2:"hermes", pygame.K_3:"zeus",
                pygame.K_4:"arjuna", pygame.K_5:"hanuman", pygame.K_6:"karna", pygame.K_r:"reset",
                pygame.K_v:"setup", pygame.K_RETURN:"start", pygame.K_TAB:"toggle",
                pygame.K_7:"pick0", pygame.K_8:"pick1", pygame.K_9:"pick2",
                pygame.K_0:"pick3", pygame.K_MINUS:"pick4", pygame.K_EQUALS:"pick5",
                pygame.K_ESCAPE:"pause", pygame.K_p:"pause", pygame.K_t:"speed", pygame.K_m:"sound"}
            for file in renpy.list_files():
                if file.startswith("images/") and file.endswith((".png", ".webp")):
                    name = file[7:].split(".")[0]
                    self.art[name] = Image(file)
                    if name.rstrip("0123456789") in HEROES or name in ("slash", "trail"):
                        self.art[name+"-"] = Transform(self.art[name], xzoom=-1)
            for i in range(len(WEAPONS)):
                name = "gear"+str(i)
                self.art[name+"-"] = Transform(self.art[name], xzoom=-1)
                self.art[name+"swing"] = Transform(self.art[name], rotate=43)
                self.art[name+"swing-"] = Transform(self.art[name+"swing"], xzoom=-1)
                self.art[name+"drop"] = Transform(self.art[name], rotate=45, zoom=.69)
                self.art[name+"mini"] = Transform(self.art[name], zoom=.43)
            self.art["grayfloor"] = Transform(self.art["floor"], matrixcolor=SaturationMatrix(0))
            self.art["icefloor"] = Transform(self.art["floor"], matrixcolor=TintMatrix("#a9d8ff") * SaturationMatrix(.1))
            self.art["book"] = Transform(self.art["modal"], xysize=(1390,830))
            for name in HEROES:
                self.art[name+"small"] = Transform(self.art[name+"mini"],zoom=.8)
                self.art[name+"preview"] = Transform(self.art[name+"18"], zoom=.53)
            for name in SCENES + ("peak",):
                stage = self.art[name+"stage"]
                self.art[name+"sky"] = Transform(stage, crop=(0,0,1600,656), yzoom=500/656.)
                self.art[name+"edge"] = Transform(stage, crop=(0,702,1600,198), yzoom=165/198.)
            for name in PROJECTILES:
                self.art[name+"big"] = Transform(self.art[name], zoom=1.65)
            self.art["arrowbig-"] = Transform(self.art["arrowbig"], xzoom=-1)
            for suffix in ("","-"):
                self.art["sweep"+suffix] = Transform(self.art["slash"+suffix], yzoom=.45)
                self.art["smash"+suffix] = Transform(self.art["slash"+suffix], yzoom=-1.42, xzoom=1.15)

        def visit(self):
            return list(self.art.values())

        def button(self, x, y):
            for cx, cy, w, h, action in self.buttons:
                if abs(cx-x) <= w/2 and abs(cy-y) <= h/2:
                    return action
            return ""

        def clear_input(self):
            self.keys.clear()
            self.pointer = self.hover = ""
            self.buttons.clear()

        def start(self, mode, first, second):
            self.match = Arena(first, second, mode, self.stage_pick, self.gear)
            self.ready = 0 if mode == "training" else 1.12
            self.setup = self.paused = False
            self.clear_input()

        def act(self, action):
            game = self.match
            if action == "guide" or (self.guide is not None and action == "pause"):
                if self.guide is None:
                    self.guide = self.inspect if self.setup else game.p1.hero
                    self.guide_side = 0
                else:
                    self.guide = None
                self.clear_input()
            elif self.guide is not None:
                if action in ("left","right","p2_left","p2_right"):
                    self.guide = (self.guide + (1 if action.endswith("right") else -1)) % len(HEROES)
                elif action == "toggle":
                    self.guide_side = 1 - self.guide_side
                    if game.p2.hero is not None:
                        self.guide = game.p2.hero if self.guide_side else game.p1.hero
                elif action in HEROES:
                    self.guide = HEROES.index(action)
                elif action in ("start","power") and game.mode == "training":
                    self.start("training", self.guide, self.rival)
                    self.guide = None
                    self.match.p1.x = TARGET - 160
                    if action == "power":
                        self.match.p1.hp = DIVINE_HP - 1
            elif action == "setup":
                self.setup = not self.setup
                self.first = self.inspect = game.p1.hero
                self.stage_pick, self.gear = game.locked, list(game.equipped)
                if game.mode != "training":
                    self.rival = game.p2.hero
                    self.choice = game.mode
                self.clear_input()
            elif self.setup:
                if action == "pause":
                    self.setup = False
                    self.clear_input()
                elif action in ("ai", "local"):
                    self.choice = action
                elif action == "toggle":
                    self.choice = "local" if self.choice == "ai" else "ai"
                elif action in HEROES:
                    self.first = self.inspect = HEROES.index(action)
                elif action.startswith("pick"):
                    self.rival = self.inspect = int(action[-1])
                elif action in ("left","right"):
                    self.first = self.inspect = (self.first + (1 if action=="right" else -1)) % len(HEROES)
                elif action in ("far","near"):
                    n = -1 if self.stage_pick is None else self.stage_pick
                    n = (n + (1 if action=="near" else -1) + 1) % (len(STAGES)+1) - 1
                    self.stage_pick = None if n == -1 else n
                elif action in ("item","p2_item"):
                    side = int(action=="p2_item")
                    self.gear[side] = not self.gear[side]
                    self.inspect = self.rival if side else self.first
                elif action in ("start", "training","jump"):
                    self.start(self.choice if action=="start" else "training", self.first, self.rival)
            elif action == "reset" or (game.champion and game.celebration == VICTORY_TIME and action == "start"):
                self.stage_pick, self.gear = game.locked, list(game.equipped)
                self.start(game.mode, game.p1.hero, game.p2.hero)
            elif game.winner is not None:
                return
            elif action == "pause":
                self.paused = not self.paused
                self.clear_input()
            elif action == "speed":
                self.slow = not self.slow
            elif action == "sound":
                self.muted = not self.muted
            elif not self.paused and self.ready <= 0:
                side = action.startswith("p2_")
                if side and game.mode != "local":
                    return
                f = game.p2 if side else game.p1
                key = action[3:] if side else action
                if key == "item":
                    game.interact(f)
                    return
                if key in HEROES:
                    game.change_hero(key)
                    return
                if key == "duck":
                    f.duck = True
                f.act("divine" if key == "power" and f.duck else key)

        def control(self, key):
            if not self.setup and self.match.mode == "local" and key in self.second:
                return self.second[key]
            return self.controls.get(key, "")

        def pad_press(self, side, action):
            if action == "guide":
                self.act("guide")
            elif self.guide is not None:
                self.act({"jump":"start","dash":"guide","strike":"toggle"}.get(action,action))
            elif self.setup:
                if action in ("left","right"):
                    delta = 1 if action=="right" else -1
                    if side:
                        self.rival = self.inspect = (self.rival+delta) % len(HEROES)
                    else:
                        self.first = self.inspect = (self.first+delta) % len(HEROES)
                elif action in ("step","setup"):
                    self.rival = self.inspect = (self.rival+(1 if action=="setup" else -1)) % len(HEROES)
                else:
                    self.act({"jump":"start", "dash":"pause", "strike":"toggle",
                              "power":"training", "pause":"pause", "cycle":"far", "duck":"near",
                              "item":"p2_item" if side else "item", "kick":"p2_item"}.get(action,""))
            elif action in ("setup","pause"):
                self.act(action)
            elif self.match.winner is not None or self.paused:
                if action == "jump":
                    self.act("start" if self.match.winner is not None else "pause")
            elif side and self.match.mode != "local":
                return
            elif action == "cycle" and self.match.mode == "training":
                self.act(HEROES[(self.match.p1.hero+1) % len(HEROES)])
            else:
                self.act(("p2_" if side else "")+action)

        def poll_pads(self):
            current = {i: inputs(x,y,buttons) for i,x,y,buttons in read_pads(renpy.emscripten)}
            for side, device in enumerate(self.pad_ids):
                if device is not None and device not in current:
                    self.pad_ids[side] = None
                    self.pad_down[side] = set()
                    if not self.setup and self.match.winner is None and self.match.mode != "training" and (not side or self.match.mode=="local"):
                        self.paused = True
                        self.clear_input()
            for device in current:
                if device not in self.pad_ids and None in self.pad_ids:
                    self.pad_ids[self.pad_ids.index(None)] = device
            held = set()
            for side, device in enumerate(self.pad_ids):
                down = current.get(device,set())
                pressed = down - self.pad_down[side]
                self.pad_down[side] = down
                if not self.focused:
                    continue
                for action in ("left","right","duck","guide") + BUTTONS[:8] + ("kick","item"):
                    if action in pressed:
                        self.pad_press(side,action)
                if not side or self.match.mode=="local":
                    held.update(("p2_" if side else "")+k for k in down)
            return held

        def event(self, ev, x, y, st):
            if ev.type == pygame.WINDOWFOCUSLOST:
                self.focused = False
                self.clear_input()
                if self.match.mode != "training" and not self.setup and self.match.winner is None:
                    self.paused = True
            elif ev.type == pygame.WINDOWFOCUSGAINED:
                self.focused = True
            elif ev.type == pygame.KEYDOWN and self.control(ev.key):
                if ev.key not in self.keys and not getattr(ev, "repeat", False):
                    self.keys.add(ev.key)
                    self.act(self.control(ev.key))
                raise renpy.IgnoreEvent()
            elif ev.type == pygame.KEYUP:
                self.keys.discard(ev.key)
            elif ev.type == pygame.MOUSEMOTION:
                self.hover = self.button(x, y)
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.pointer = self.button(x, y)
                self.act(self.pointer)
                raise renpy.IgnoreEvent()
            elif ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
                self.pointer = ""
                raise renpy.IgnoreEvent()

        def draw_roster(self, art, label, bar, button, portrait, zone):
            pad = self.pad_ids[0] is not None
            gold, blue, coral = "#ffda8b", "#96eeff", "#ffae91"
            i = self.inspect
            if self.hover in HEROES:
                i = HEROES.index(self.hover)
            elif self.hover.startswith("pick"):
                i = int(self.hover[-1])
            scene = self.stage_pick if self.stage_pick is not None else i
            art(SCENES[scene]+"stage",800,450)
            bar(0,0,1600,900,"#080c22a0")
            bar(0,0,1600,145,"#0a0e24af")
            label("Choose your champions",800,48,41,gold,True)
            button(663,111,"ai","Versus AI",self.choice=="ai")
            button(937,111,"local","Two players",self.choice=="local")
            label("OLYMPUS",214,54,30,gold,True)
            label("First to two wins",214,99,21)
            button(1380,77,"guide","Moves   "+("L3" if pad else "G"))
            for side,cx,pick in ((0,270,self.first),(1,1330,self.rival)):
                color = coral if side else blue
                bar(cx-218,167,436,550,"#111328d9")
                bar(cx-218,167,436,3,color)
                title = "Computer" if side and self.choice=="ai" else "Player "+str(side+1)
                label(title+"   ·   "+HEROES[pick].title(),cx,204,25,color,True)
                for j,name in enumerate(HEROES):
                    x,y = cx+136*(j%3-1),287+134*(j//3)
                    portrait(x,y,j,pick==j,("7890-=B[]" if side else "123456ZYU")[j],"pick"+str(j) if side else name)
                    label(name.title(),x,y+65,19,gold if j==pick else "#fff4d9")
                key = ("R2" if side else "L2") if pad else ("." if side else "N")
                action = "p2_item" if side else "item"
                art("gear"+str(pick)+"mini",cx-164,668)
                button(cx,668,action,WEAPONS[pick] if self.gear[side] else "Equip weapon",self.gear[side])
                label(key,cx+160,668,23,color)
            bar(516,167,568,550,"#0d1127bb")
            bar(516,167,568,3,gold)
            role, form, info = FORMS[i]
            label(HEROES[i].title(),800,210,39,gold,True)
            label(ORIGINS[i]+" mythology   ·   "+role,800,250,22,blue)
            art(HEROES[i]+"18",800,397)
            label("Divine   ·   "+form,800,588,26,gold,True)
            split = info.rfind(" ",0,len(info)//2+5)
            label(info[:split],800,623,19)
            label(info[split+1:],800,649,19)
            label(POWERS[i]+"   /   "+WEAPONS[i],800,689,20,blue)
            bar(0,739,1600,161,"#0a0e24e9")
            button(270,807,"training","Training   "+("△" if pad else "Space"))
            button(1330,807,"start","Fight   "+("×" if pad else "Enter"),True)
            label("Stage   ·   "+("Auto" if self.stage_pick is None else STAGES[scene]),800,784,26,gold,True)
            label("Random home, then winner’s home" if self.stage_pick is None else "Locked for the match",800,822,19)
            for x,arrow,action in ((532,"←","far"),(1068,"→","near")):
                art("tile",x,799)
                label(arrow,x,799,36,blue if self.hover==action else gold)
                zone(x,799,96,98,action)
            label("Stick   Hero     L1 / R1   Rival     D-pad up / down   Stage     □   Mode" if pad else
                  "Hover for details     ·     W / S   Stage     ·     Tab   Mode     ·     N / .   Toggle weapons",800,874,18,blue)

        def draw_guide(self, duel, pad1, pad2, art, label, bar, button, zone):
            i, side = self.guide, self.guide_side
            pad = pad2 if side else pad1
            gold, blue = "#ffda8b", "#94edff"
            art("book",800,450)
            label("Move List",800,96,36,gold,True)
            label("×",1410,98,36,gold)
            zone(1410,98,65,58,"guide")
            for j,name in enumerate(HEROES):
                x = 800 + (j-4)*113
                zone(x,188,110,134,name)
                art("tile",x,175)
                art(name+"mini",x,175)
                if i == j or self.hover == name:
                    art("active",x,175)
                label(name.title(),x,240,20,gold if i==j else "#fff4d9")
            for x,arrow,action in ((250,"←","left"),(1350,"→","right")):
                label(arrow,x,180,40,gold)
                zone(x,180,110,100,action)
            if pad:
                punch,kick,power,duck,jump,dash,step = ("□","R2","△","↓","×","○","L1")
            elif side:
                punch,kick,power,duck,jump,dash,step = ("J","H","K","U","O","L","I")
            else:
                punch,kick,power,duck,jump,dash,step = ("Q","F","E","X","Space","Shift","C")
            def sequence(keys):
                return " → ".join(punch if k=="P" else kick for k in keys)
            keys, title = SIGNATURES[i]
            rows = (
                ("Basic attacks", (("Jab",punch),("Uppercut","Toward + "+punch),
                    ("Low punch",duck+" + "+punch),("High kick",kick),
                    ("Side kick","Toward + "+kick),("Low kick",duck+" + "+kick),
                    ("Dive kick",jump+" → "+kick),("Rush strike",dash+" → "+punch))),
                ("Combinations", (("Cross",sequence("PP")),("Body hook",sequence("KP")),
                    ("Side kick",sequence("PK")),("Sweep",sequence("KK")),
                    (FINISHERS[i],sequence("PPP")),(title,sequence(keys)),
                    ("Charged cast",sequence("PP")+" → "+power),(POWERS[i],power))))
            for col,(heading,entries) in enumerate(rows):
                x = 392+410*col
                label(heading,x,290,24,gold,True)
                for j,(move,command) in enumerate(entries):
                    y = 335+39*j
                    if j%2==0:
                        bar(x-196,y-18,392,36,"#100e2d88")
                    label(move,x-89,y,19,gold if move==title else "#fff4d9")
                    label(command,x+99,y,19,blue)
            role, form, info = FORMS[i]
            label(form,1210,290,24,gold,True)
            art(HEROES[i]+"preview",1210,384)
            label(role+"   ·   8 seconds",1210,483,20,gold)
            label(duck+" + "+power+"   below %d HP" % DIVINE_HP,1210,515,20,blue)
            split = info.rfind(" ",0,32)
            label(info[:split],1210,557,18)
            label(info[split+1:],1210,585,18)
            label("Once per round",1210,620,18,gold)
            item_key = "L2" if pad else "Period" if side else "N"
            label("0.8s per hit     +   Hold together     →   In sequence     "+step+"   Step     "+item_key+"   Pick up / throw",800,668,19,blue)
            if duel:
                button(650,745,"toggle","P%d   ·   Switch"%(side+1))
                button(950,745,"guide","Back",True)
            else:
                button(520,745,"toggle","P%d   ·   Switch"%(side+1))
                button(800,745,"start","Practice   "+("×" if pad1 else "Enter"),True)
                button(1080,745,"power","Try Divine   "+("△" if pad1 else "E"))
            label("Left / Right   Hero     Tab / □   Controls     G / L3   Close",800,805,17,gold)

        def render(self, width, height, st, at):
            held = self.poll_pads()
            game = self.match
            a, b = game.p1, game.p2
            duel = game.mode != "training"
            elapsed = max(0, st - self.last) if self.last is not None else 0
            self.last = st
            self.time += elapsed
            if elapsed > 0:
                self.frames += 1
            if self.time >= .5:
                self.fps = round(self.frames / self.time)
                self.time = self.frames = 0
            held.update(self.control(k) for k in self.keys)
            held.add(self.pointer)
            if self.guide is None and not self.paused and not self.setup and game.winner is None:
                a.duck = "duck" in held
                if game.mode == "local":
                    b.duck = "p2_duck" in held
                if self.ready > 0:
                    self.ready = max(0, self.ready-elapsed)
                else:
                    game.advance(elapsed * (.5 if self.slow else 1), ("right" in held) - ("left" in held),
                                 ("p2_right" in held) - ("p2_left" in held),
                                 ("near" in held) - ("far" in held), ("p2_near" in held) - ("p2_far" in held))
            if game.winner is not None and not self.setup and self.guide is None and not self.paused:
                game.finish_round(min(.1,elapsed))
                if game.p1 is not a:
                    a, b = game.p1, game.p2
                    self.ready = 1.12
                    self.clear_input()
            celebrating = game.celebration is not None and game.celebration < VICTORY_TIME
            sounds = a.sounds + b.sounds
            if sounds and not self.muted:
                renpy.sound.play(("hit" if "hit" in sounds else sounds[-1]) + ".wav")
            a.sounds.clear()
            b.sounds.clear()
            r = renpy.Render(1600, 900)

            def draw(obj, x, y, center=False):
                pic = renpy.render(obj, 1600, 900, st, at)
                if center:
                    w,h = pic.get_size()
                    x -= w/2
                    y -= h/2
                r.blit(pic, (round(x), round(y)))

            def art(name, x, y):
                draw(self.art[name], x, y, True)

            def label(value, x, y, size=21, color="#fff4d9", fancy=False):
                key = (str(value), size, color, fancy)
                if key not in self.words:
                    if len(self.words) >= 300:
                        self.words.clear()
                    self.words[key] = Text(str(value), size=size, bold=True, color=color, substitute=False,
                        font="Cinzel.ttf" if fancy else "DejaVuSans.ttf", outlines=[(2,"#151028c9",0,1)])
                draw(self.words[key], x, y, True)

            def bar(x, y, w, h, color):
                if round(w) > 0:
                    fill = renpy.Render(round(w), h)
                    fill.fill(color)
                    r.blit(fill,(x,y))

            t, hero = a.clock, HEROES[a.hero]
            gold = "#ffda8b"
            realm = game.locked is None and game.winner is None and (a.divine or b.divine)
            stage = "peak" if realm else SCENES[game.stage]
            draw(self.art[stage+"sky"],0,0)
            draw(self.art[{"ink":"grayfloor","winter":"icefloor"}.get(stage,"floor")],0,500)
            draw(self.art[stage+"edge"],0,735)
            for i in range(64 if stage=="winter" else 12):
                x = (113*i + t*((85 if a.hero==1 else 22)+i%7*6)) % 1640 - 20
                y = (73*i + 17*math.sin(t+i) + t*24) % 700
                if stage == "winter":
                    bar(x,y,3+i%4,3+i%4,"#ffffffdf")
                elif stage != "ink":
                    art("spark" if realm or game.stage in (2,5,7) else "petal",x,y)

            def zone(x, y, w, h, action):
                self.buttons.append((x, y, w, h, action))

            def button(x, y, action, title, selected=False):
                zone(x, y, 240, 54, action)
                lit = selected or action == self.hover
                art("chosen" if lit else "button",x,y)
                label(title,x,y,22,"#fff4d9" if lit else gold)

            def portrait(cx, cy, index, active, key, action):
                name = HEROES[index]
                zone(cx,cy,98,108,action)
                art("tile",cx,cy)
                art(name+"mini",cx,cy)
                if active or self.hover == action:
                    art("active",cx,cy)
                art("key",cx-33,cy+36)
                label(key,cx-33,cy+36,18)

            def fighter(f, tag):
                pose = f.pose
                facing = f.attack_facing if pose in (6,7,9,11,12,13,14,15,16,17) else f.facing
                flip = "-" if facing < 0 else ""
                foot = 620 + f.z
                px = f.x
                if celebrating and f.hp:
                    px += (800-f.x)*.82*(1-math.cos(min(1,game.celebration/1.35)*math.pi))/2
                    flip = ""
                art("shadow",px,foot)
                if f.age("dash") < .16:
                    art("trail"+("-" if f.facing<0 else ""), f.x-134*f.facing, foot-111-f.y)
                if f.age("step") < .22:
                    art("trail"+("-" if f.step_dir<0 else ""), f.x-118*f.step_dir, foot-57)
                lift = f.y
                if celebrating:
                    if f.hp:
                        age = game.celebration
                        rise = min(1, age/.55, max(0, (2.12-age)/.75))
                        lift = min(170,foot-423) * math.sin(rise*math.pi/2)
                        art("halo",px,foot-160-lift)
                        for i in range(24):
                            angle = i*math.pi/12 + age*2
                            art("spark",px+180*math.cos(angle),foot-150-lift+166*math.sin(angle))
                        art(HEROES[f.hero]+"18"+flip,px,foot-160-lift)
                    else:
                        art(HEROES[f.hero]+("23" if f.hero<7 else "8")+flip,f.x,foot-160)
                    return
                if f.divine:
                    if pose < 6 or f.age("divine") < .28:
                        pose = 18
                        lift += 7 + 6*math.sin(5*t)
                    if pose != 18 or f.hero != 6:
                        art("halo",f.x,foot-160-lift)
                    for i in range(10):
                        angle = i*.628 + t*2
                        art("spark",f.x+156*math.cos(angle),foot-150-lift+147*math.sin(angle))
                native = f.hero < 7 and f.weapon == f.hero
                if not native:
                    if f.hero < 7:
                        pose = (19,20,21,22,21,21,14,15,23,24,21,25,15,26)[pose] if pose < 14 else pose
                    else:
                        pose = {4:2,5:2,6:14,10:2,12:15}.get(pose,pose)
                art(HEROES[f.hero]+str(pose)+flip, f.x, foot-160-lift)
                if f.weapon is not None and (not native or 14 <= pose <= 17) and pose != 18:
                    dx,dy = {14:(105,(157,153,177,157,164,164,169,180,161)[f.hero]),
                             15:(48,212),16:(119,93),8:(33,62),23:(36,59),
                             9:(54,68),24:(54,68)}.get(pose,(51,138))
                    swing = pose in (14,16)
                    grip = 28 if swing else 16
                    art("gear"+str(f.weapon)+("swing" if swing else "")+flip,
                        f.x+facing*(dx+grip),foot-lift-dy-(0 if swing else grip))
                if tag:
                    label(tag,f.x,foot-(332 if f.divine else 189 if f.crouching else 279)-f.y,20,blue if f is a else coral)
                x = 1380 if f is b else 220
                if f.age("step") < .35:
                    label("Sidestep",x,213,25,blue)
                elif f.age("landed") < .85 and f.combo:
                    label(("%d hits   " % f.combo if f.combo>1 else "")+f.last_hit,x,213,24,gold)
                elif f.crouching:
                    label("Crouching",x,213,23,blue)
                if f.age("swap") < .28:
                    for i in range(7):
                        art("spark",f.x+99*math.cos(3*i),foot-5-850*f.age("swap")-i*9)

            def effects(f):
                if f.age("hit") < .14:
                    art("flash",f.x,516+f.z-f.y)
                for kind,start,x,y,face,z in f.effects:
                    offset = z - 80
                    age = t - start
                    if kind.isdigit():
                        label(kind,min(1550,max(50,x+125*face)),550+offset-y-120*age,34,gold,True)
                    elif kind == "bolt":
                        if age < .2 or .24 < age < .32:
                            art("beam",x+22,278+offset)
                    elif kind in ("slash","sweep","smash"):
                        if age < .18:
                            art(kind+("-" if face<0 else ""),x+face*(87+age*290),(644 if kind=="sweep" else 580)+offset-y)
                    else:
                        px = x + face*age*PROJECTILES[kind][0]
                        if kind == "quake":
                            art("sweep"+("-" if face<0 else ""),px,659+offset)
                            art("quake",px,647+offset)
                        elif kind == "arrow":
                            art("arrowbig-" if face<0 else "arrowbig",px,573+offset)
                        elif kind == "sun":
                            art("sunbig",px,530+offset-12*math.sin(13*age))
                        else:
                            art(kind+"big",px,594+offset-18*math.sin(13*age))

            def skills(f, start, spacing, keys, prefix):
                icons = ("strike",POWER_ICONS[f.hero],"dash")
                for i,action in enumerate(("strike","power","dash")):
                    cx = start+i*spacing
                    if keys:
                        zone(cx,820,112,140,prefix+action)
                    art("tile",cx,804)
                    art(icons[i],cx,804)
                    if self.hover == prefix+action or f.age(action) < .14:
                        art("active",cx,804)
                    if f.cool[action] > 0:
                        bar(cx-38,766,76,76,"#0b0925ce")
                        label("%.1f"%f.cool[action],cx,803,25)
                    if keys:
                        wide = keys[i]=="Shift"
                        kx = cx - (8 if wide else 33)
                        art("space" if wide else "key",kx,841)
                        label(keys[i],kx,841,18)
                    label(("Punch",POWERS[f.hero],"Dash")[i],cx,878,20)

            def status(f, tag, mirror):
                x = 1510 if mirror else 90
                name = HEROES[f.hero]
                label(name.title(),1600-260 if mirror else 260,46,30,"#fff4d9",True)
                label(tag,1103 if mirror else 497,48,21,coral if mirror else blue)
                life = round(407*f.hp/MAX_HP)
                stamina = round(336*f.energy/100)
                left = 1467-life if mirror else 133
                bar(left,80,life,21,"#e84b56" if mirror else "#258ee9")
                bar(left,80,life,4,"#ffaaa2" if mirror else "#8cdfff")
                bar(1467-stamina if mirror else 133,114,stamina,8,"#24dabd")
                label("%d / %d" % (f.hp,MAX_HP),1260 if mirror else 340,90,17)
                art(name+"face",x,81)

            self.buttons.clear()
            blue, coral = "#91eaff", "#ffae91"
            tag = "CPU" if game.mode == "ai" else "P2"
            if self.setup and self.guide is None:
                self.draw_roster(art,label,bar,button,portrait,zone)
                renpy.redraw(self,0)
                return r
            if game.winner is None:
                for item in game.items:
                    name = "gear"+str(item.kind)
                    if item.thrower:
                        art(name+("-" if item.vx<0 else ""),item.x,490+item.z+90*(item.age/.72)**3)
                    else:
                        art(name+"drop",item.x,608+item.z)
                        label(WEAPONS[item.kind],item.x,645+item.z,17,gold)
            if a.z < b.z:
                fighter(a,"P1" if duel else "")
            if duel:
                fighter(b, tag)
            else:
                art("shadow",TARGET,617)
                hit = b.age("hit")
                if b.hp or int(hit*12)%2:
                    art("dummy",TARGET + (8*math.sin(hit*63) if hit<.2 else 0),514)
                label("Training Dummy",TARGET,352,21)
                art("healthframe",TARGET,380)
                bar(TARGET-85,376,170*b.hp/MAX_HP,8,"#ff6050")
                bar(TARGET-85,376,170*b.hp/MAX_HP,2,"#ffc287")
                if a.hits:
                    label("Hits  %d   /   Damage  %d" % (a.hits,a.damage),TARGET,318,19,gold)
            if a.z >= b.z:
                fighter(a, "P1" if duel else "")
            if game.winner is None:
                effects(a)
                effects(b)
            art("duelhud" if duel else "hud",800,450)
            fps = "%d FPS" % self.fps if self.fps else "FPS"
            pad1, pad2 = (p is not None for p in self.pad_ids)
            padkeys = ("□","△","○")
            p1keys = padkeys if pad1 else ("Q","E","Shift")
            p2keys = padkeys if pad2 else ("J","K","L")
            setup_key = "R1" if pad1 else "V"
            if duel:
                label("Round %d    ·    %d – %d" % (game.round_number,*game.score),800,38,27,gold,True)
                status(a,"P1",False)
                status(b,tag,True)
                skills(a,83,128,p1keys,"")
                skills(b,1261,128,p2keys if game.mode=="local" else (),"p2_")
                for x,side,color,jump in ((521,"",blue,"Space"), (1079,"p2_",coral,"O")):
                    if side and game.mode=="ai":
                        label("Computer",x,810,23,coral)
                        label("Controlled by AI",x,847,18)
                        continue
                    pad = pad2 if side else pad1
                    for j,action in enumerate(("left","far","near","right")):
                        cx = x-78+j*52
                        zone(cx,770,52,27,side+action)
                        label(("←↑↓→" if side or pad else "AWSD")[j],cx,770,18,color)
                    for cy,key,action,title in ((798,"×" if pad else jump,"jump","Jump"),
                            (825,"R2" if pad else ("H" if side else "F"),"kick","Kick"),
                            (852,"↓" if pad else ("U" if side else "X"),"duck","Crouch"),
                            (879,"L1" if pad else ("I" if side else "C"),"step","Step")):
                        zone(x,cy,212,26,side+action)
                        label(key+"   "+title,x,cy,18,blue if side+action in held else "#fff4d9")
                button(800,809,"setup","Match setup  ("+setup_key+")")
                label(fps,800,863,19,"#94f4d2")
                if self.ready > 0 or t < .48:
                    label(STAGES[game.stage],800,308,26,"#fff4d9",True)
                    label("Ready" if self.ready > 0 else "Fight!",800,389,60,gold,True)
            else:
                label("Training Grounds",800,38,29,gold,True)
                button(665,137,"setup","1 vs 1    ("+setup_key+")")
                label("Celestial Eclipse" if realm else STAGES[game.stage],800,191,23,gold,True)
                label(hero.title(),260,59,32,"#fff4d9",True)
                bar(136,92,254*a.energy/100,14,"#17c9be")
                bar(136,92,254*a.energy/100,4,"#83fff3")
                art(hero+"face",90,81)
                label("Stamina",205,130,17)
                label("%d / 100" % a.energy,339,130,17)
                label(fps,1223,62,20,"#94f4d2")
                for i,name in enumerate(HEROES):
                    cx = 50+i*74
                    zone(cx,818,73,112,name)
                    art(name+"small",cx,816)
                    label("123456ZYU"[i],cx,870,18,gold if i==a.hero else "#fff4d9")
                    if i==a.hero or self.hover==name:
                        bar(cx-29,850,58,3,gold)
                skills(a,762,139,p1keys,"")
                for j,action in enumerate(("left","far","near","right")):
                    cx = 1135+j*48
                    zone(cx,780,46,41,action)
                    art("key",cx,780)
                    label(("←↑↓→" if pad1 else "AWSD")[j],cx,780,19,blue if action in held else gold)
                for x,y,key,name,title in (
                        (1440,780,"×" if pad1 else "Space","jump","Jump"),
                        (1210,825,"R2" if pad1 else "F","kick","Kick"),
                        (1440,825,"↓" if pad1 else "X","duck","Crouch"),
                        (1210,870,"L1" if pad1 else "C","step","Step"),
                        (1440,870,"L3" if pad1 else "G","guide","Moves")):
                    zone(x,y,210,41,name)
                    label(key,x-46,y,19,blue if name in held else gold)
                    label(title,x+48,y,19)
                if a.age("landed") < 1 and a.history:
                    seq = " → ".join(dict(P=p1keys[0],K="R2" if pad1 else "F",E=p1keys[1])[key] for key in a.history)
                    label(seq,800,250,27,blue)
                if pad1:
                    label("D-pad up   Change hero",340,886,17,blue)
            if duel and not celebrating:
                button(800,193,"guide","Moves   ("+("L3" if pad1 else "G")+")")
            elif not duel:
                button(935,137,"guide","Moves   ("+("L3" if pad1 else "G")+")")
            for f, x, chord in ((a,286,"↓ + △" if pad1 else "X + E"),(b,1314,"↓ + △" if pad2 else "U + K")):
                if f.hero is None or game.winner is not None:
                    continue
                side = f is b
                key = "L2" if (pad2 if side else pad1) else "." if side else "N"
                near = any(item.reachable(f) for item in game.items)
                held_name = WEAPONS[f.weapon] if f.weapon is not None else "Fists"
                if not side or game.mode=="local":
                    held_name += "    "+key+"  "+("Throw" if f.weapon is not None else "Pick up" if near else "Grab")
                    zone(x,257,300,38,"p2_item" if side else "item")
                bar(x-144,238,288,38,"#15152bc9")
                label(held_name,x,257,18,gold if near or f.weapon is not None else "#fff4d9")
                if not duel and f.hp < MAX_HP:
                    label("%d HP" % f.hp,492,108,19,gold)
                if f.divine:
                    title = FORMS[f.hero][1]+"   %.1fs" % (DIVINE_TIME-f.age("divine"))
                elif f.ready:
                    title = "Divine ready" if f is b and game.mode=="ai" else "Divine   "+chord
                    if f is a or game.mode=="local":
                        zone(x,166,320,40,"divine" if f is a else "p2_divine")
                elif f.age("corrode") < 3 and f.target.divine:
                    title = "Corroding"
                else:
                    continue
                bar(x-160,146,320,40,"#201334ee")
                label(title,x,166,21,gold)
            for i, name in enumerate(() if celebrating else ("speed","sound","reset","pause")):
                cx,cy = (692+i*72,130) if duel else (1334+i*70,62)
                zone(cx,cy,60,60,name)
                art("silent" if name=="sound" and self.muted else name,cx,cy)
                if name == "speed":
                    label("½×" if self.slow else "1×",cx,cy,20)
                if self.hover == name:
                    art("hover",cx,cy)
                    label(("Speed (T)","Audio (M)","Reset (R)","Pause (P)")[i],min(cx,1515),cy+52,19)

            if self.guide is not None or self.setup or self.paused or game.winner is not None:
                self.buttons.clear()
                if not celebrating or self.guide is not None:
                    bar(0,0,1600,900,"#100e29ac")
            if self.guide is not None:
                self.draw_guide(duel, pad1, pad2, art, label, bar, button, zone)
            elif celebrating:
                if game.winner:
                    champion = a if game.winner == 1 else b
                    text = HEROES[champion.hero].title() + (" wins the match" if game.champion else " wins the round")
                else:
                    text = "Draw   ·   Replay round"
                bar(488,682,624,56,"#100e29d9")
                label(text,800,710,34,gold,True)
            elif game.winner is not None:
                art("modal",800,450)
                winner = a if game.winner==1 else b
                if game.winner:
                    art(HEROES[winner.hero]+"face",800,310)
                    label(("Player 1" if game.winner==1 else ("Computer" if game.mode=="ai" else "Player 2"))+" wins!",800,420,39,gold,True)
                    label("%s   ·   %d – %d" % (HEROES[winner.hero].title(), *game.score),800,483,24)
                else:
                    label("Draw",800,407,46,gold,True)
                button(665,600,"setup","Match setup  ("+setup_key+")")
                button(935,600,"reset","Rematch  (×)" if pad1 else "Rematch  (R)",True)
            elif self.paused:
                art("modal",800,450)
                label("Duel paused" if duel else "Training paused",800,261,36,gold,True)
                tips = (
                    "P1   WASD  Move    Q  Punch    F  Kick    E  Power    X  Crouch",
                    "P2   Arrows  Move    J  Punch    H  Kick    K  Power    U  Crouch"
                    if game.mode=="local" else "Move up or down to evade an incoming attack.",
                    "DualSense    ×  Jump    ○  Dash    □  Punch    R2  Kick    △  Power",
                    "G / L3   Open the move list and Divine guide",
                    "Below 240 HP, hold crouch and press power.",
                    "T   Speed %s      M   Sound %s      R   Reset" % ("½×" if self.slow else "1×","off" if self.muted else "on"))
                for i,line in enumerate(tips):
                    label(line,800,325+i*44,17 if i<3 else 20,gold if i in (2,5) else "#fff4d9")
                button(665,629,"setup","Match setup  ("+setup_key+")")
                button(935,629,"pause","Resume  (×)" if pad1 else "Resume  (P)")
            renpy.redraw(self, 0)
            return r

label main_menu:
    return

label start:
    $ renpy.block_rollback()
    $ renpy.call_screen("training")
    return

screen training():
    default arena_view = TrainingGrounds()
    add arena_view

