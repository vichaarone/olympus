"""Deterministic combat simulation. Distances are in 1600 x 900 game pixels."""
import random

HEROES = ("athena", "hermes", "zeus", "arjuna", "hanuman", "karna", "shiva", "thor", "anubis")
POWERS = ("Aegis", "Whirlwind", "Thunder", "Sky Arrow", "Quake", "Sun Disc", "Trident", "Storm Rune", "Soul Seal")
STAGES = ("Owl Sanctuary", "Windward Pass", "Storm Throne", "Indraprastha", "Kishkindha", "Anga", "Kailash", "Fjord Hall", "Duat", "Ink & Ash", "Frostkeep")
SCENES = HEROES + ("ink", "winter")
ORIGINS = ("Greek",)*3 + ("Indian",)*4 + ("Norse", "Egyptian")
WEAPONS = ("Owl Spear", "Caduceus", "Sky Bolt", "Gandiva", "Gada", "Sun Lance", "Trishula", "Mjolnir", "Was Scepter", "Oak Stick", "Ice Club", "Bamboo")
MAX_HP = 600
DIVINE_HP = MAX_HP * 2 // 5
VICTORY_TIME = 2.5
FINISHERS = ("Shield Breaker", "Gale Kick", "Titan Smash", "Bow Breaker", "Gada Slam", "Solar Cleave", "Trident Fall", "Sky Splitter", "Final Verdict")
STRIKE_DAMAGE = (30, 24, 36, 26, 35, 32, 31, 35, 29)
POWER_ICONS = ("aegis", "wind", "bolt", "arrow", "quake", "sun", "trident", "rune", "seal")
# Speed, damage, jump clearance, can duck.
PROJECTILES = {
    "aegis": (1180, 80, 130, True),
    "wind": (1180, 70, 130, False),
    "arrow": (1750, 76, 130, True),
    "quake": (900, 88, 55, False),
    "sun": (1000, 85, 200, True),
    "trident": (1280, 82, 125, False),
    "rune": (970, 89, 115, False),
    "seal": (1380, 78, 140, True),
}
# Hero order matches the portrait bar and keyboard shortcuts.
FORMS = (
    ("Guardian", "Mirror Aegis", "Block 40% of each hit and reflect that damage."),
    ("Speed", "Winged Dawn", "Move 10% faster and take 20% less damage."),
    ("Storm", "Tempest King", "Every third hit adds 35 lightning damage."),
    ("Archer", "Astral Archer", "Sky Arrow pierces crouch and adds 30 damage."),
    ("Strength", "Mountain Bearer", "Hits deal 25% more damage plus 6 extra."),
    ("Solar", "Sun Incarnate", "Recover half the damage you deal as health."),
    ("Mystic", "Nataraja", "Heal 6 HP/s. Hits corrode for up to 3s at 5 HP/s."),
    ("Vanguard", "Stormheart", "Take 25% less damage. Hits add heavy knockback."),
    ("Judge", "Soul Keeper", "Hits drain 20 stamina and restore 12 HP."),
)
SIGNATURES = (
    ("PPK", "Owl Talon"), ("PKP", "Wind Cutter"), ("KPP", "Storm Hammer"),
    ("KPK", "Crescent Bow"), ("KKP", "Mountain Fist"), ("PKK", "Sun Wheel"),
    ("KKK", "Tandava"), ("KPP", "Fjord Crash"), ("PKP", "Soul Bind"),
)
# Name, pose, damage adjustment, reach, effect.
BLOWS = {
    "P": ("Jab", 14, 0, 209, "slash"),
    "K": ("High kick", 11, 3, 224, "slash"),
    "PP": ("Cross", 6, 5, 216, "slash"),
    "PK": ("Side kick", 17, 7, 232, "slash"),
    "KP": ("Body hook", 16, 5, 198, "sweep"),
    "KK": ("Low kick", 9, 6, 233, "sweep"),
    "upper": ("Uppercut", 15, 9, 190, "slash"),
    "low": ("Low punch", 16, 0, 202, "sweep"),
    "rush": ("Rush strike", 6, 12, 274, "slash"),
}
DIVINE_TIME = 8
TARGET = 1140
STEP = 1 / 120


class Fighter:
    def __init__(self, hero, x, facing):
        self.weapon = None
        self.hero = hero
        self.x, self.y, self.z = x, 0, 0
        self.direction = self.divine_hits = self.pulses = 0
        self.run = self.vy = self.clock = 0
        self.facing = facing
        self.energy = 100
        self.hp, self.hits, self.damage = MAX_HP, 0, 0
        self.cool = dict(strike=0, power=0, dash=0, step=0)
        self.times = {}
        self.effects = []
        self.sounds = []
        self.moving = False
        self.lightning = False
        self.attack_facing = facing
        self.duck = False
        self.step_dir = self.recoil = 0
        self.chain = self.history = ""
        self.combo = self.bonus = 0
        self.buffered = False
        self.attack_pose = 6
        self.move_name = ""
        self.last_hit = ""
        self.diving = False

    def age(self, event):
        return self.clock - self.times.get(event, -100)

    @property
    def crouching(self):
        return self.duck and not (self.y or self.vy) and self.age("step") >= .22 and self.age("dash") >= .16

    @property
    def ready(self):
        return self.hero is not None and 0 < self.hp < DIVINE_HP and "divine" not in self.times

    @property
    def divine(self):
        return self.age("divine") < DIVINE_TIME - 1e-8

    def strike(self, key):
        seq = (self.chain if self.age("strike") < .8 else "") + key
        self.chain = ""
        if self.y or self.vy:
            self.move_name, self.attack_pose = "Dive kick", 13
            self.vy = -740
            self.diving = True
            return
        if self.crouching:
            blow = BLOWS["low" if key == "P" else "KK"]
        elif self.age("dash") < .24:
            blow = BLOWS["rush"]
        elif len(seq) == 3:
            signature, title = SIGNATURES[self.hero]
            if seq == "PPP":
                blow = FINISHERS[self.hero], 11 if self.hero == 1 else 12, (25,29,30,27,32,28,30,31,28)[self.hero], 245, "smash"
            elif seq == signature:
                blow = title, 12 if key == "P" else 11, 37, 260, "smash"
            elif key == "P":
                blow = "Rising fist", 15, 18, 220, "smash"
            else:
                blow = "Heel breaker", 17, 20, 244, "smash"
        elif len(seq) == 1 and self.direction * (self.target.x-self.x) > 0:
            blow = BLOWS["upper" if key == "P" else "PK"]
        else:
            blow = BLOWS[seq]
        self.move_name, self.attack_pose, bonus, reach, kind = blow
        if self.weapon is not None and key == "P":
            reach += 52
            bonus += 9 if self.weapon < len(HEROES) else 6
            if len(seq) == 1:
                self.move_name = WEAPONS[self.weapon]
        if kind == "smash":
            self.cool["strike"] = .46
        self.effects.append((kind, self.clock, self.x, self.y, self.facing, self.z))
        target = self.target
        high = self.attack_pose in (6,11,14) and kind == "slash"
        close = -32 <= (target.x-self.x)*self.facing <= reach
        aligned = abs(self.y-target.y) < (75 if kind=="sweep" else 130) and abs(self.z-target.z) <= 48
        if close and aligned and not (high and target.crouching):
            if self.hit(STRIKE_DAMAGE[self.hero] + bonus):
                self.history = seq
                if kind == "smash" and target.hero is not None:
                    target.recoil = self.facing * 910
                elif len(seq) < 3:
                    self.chain = seq

    def act(self, action):
        if not self.hp or (self.target.hero is not None and not self.target.hp):
            return
        if action == "divine":
            if self.ready:
                self.times["divine"] = self.clock
                self.sounds.append("power")
            return
        if action in ("left", "right"):
            self.direction = 1 if action == "right" else -1
            if self.age("dash") >= .16 and self.age("step") >= .22:
                self.facing = 1 if action == "right" else -1
            return
        if action in HEROES and self.target.hero is None:
            self.hero = HEROES.index(action)
            self.chain, self.combo, self.history = "", 0, ""
            self.times.pop("divine", None)
            self.divine_hits = self.pulses = 0
            self.buffered = self.diving = False
            self.times["swap"] = self.clock
            self.sounds.append("swap")
            return
        if self.age("step") < .22 or self.diving:
            return
        attack = action
        if action == "kick":
            action = "strike"
        if action == "jump":
            if self.y or self.vy:
                return
            self.vy = 850
        elif action in self.cool:
            if action == "step" and (self.y or self.vy or self.age("dash") < .16):
                return
            if action == "strike" and 0 < self.cool[action] <= .13:
                self.buffered = attack
                return
            cost = {"strike": 0, "power": 35, "dash": 18, "step": 15}[action]
            if self.cool[action] > 0 or self.energy < cost:
                return
            self.energy -= cost
            self.cool[action] = {"strike": .25, "power": 2.4, "dash": .75, "step": .85}[action]
            if action in ("strike","power"):
                if self.target.hero is not None:
                    self.facing = 1 if self.x <= self.target.x else -1
                self.attack_facing = self.facing
            self.buffered = False
            if action == "strike":
                self.strike("K" if attack == "kick" else "P")
            elif action == "step":
                self.facing = 1 if self.target.x >= self.x else -1
                self.step_dir = -self.facing
            elif action == "power":
                self.bonus = 25 if len(self.chain) == 2 and self.age("strike") < .8 else 0
                self.history = (self.chain if self.bonus else "") + "E"
                self.chain = ""
                self.move_name = ("Charged " if self.bonus else "") + POWERS[self.hero]
                self.cool["strike"] = max(.25, self.cool["strike"])
                kind = POWER_ICONS[self.hero]
                origin = self.target.x if kind == "bolt" else self.x
                self.effects.append((kind, self.clock, origin, self.y, self.facing, self.target.z if kind == "bolt" else self.z))
                if kind == "bolt":
                    self.lightning = True
        else:
            return
        self.times[action] = self.clock
        self.sounds.append("dash" if action=="step" else action)

    def damage_target(self, amount):
        target = self.target
        amount = min(amount, target.hp)
        target.hp -= amount
        self.damage += amount
        target.times["hit"] = self.clock
        self.effects.append((str(amount), self.clock, target.x, target.y, self.facing, target.z))
        return amount

    def hit(self, amount):
        target = self.target
        if target.hp <= 0 or target.age("step") < .18:
            return False
        self.combo = self.combo + 1 if self.age("landed") < .85 else 1
        self.last_hit = self.move_name
        self.times["landed"] = self.clock
        self.hits += 1
        if self.divine:
            self.divine_hits += 1
            if self.hero == 2 and self.divine_hits % 3 == 0:
                amount += 35
                self.effects.append(("bolt", self.clock, target.x, 0, self.facing, target.z))
            elif self.hero == 4:
                amount = round(amount * 1.25) + 6
            elif self.hero == 6:
                target.times["corrode"] = self.clock
            elif self.hero == 7 and target.hero is not None:
                target.recoil = self.facing * 1180
            elif self.hero == 8:
                target.energy = max(0, target.energy-20)
                if self.hp:
                    self.hp = min(MAX_HP, self.hp+12)
        if target.divine:
            if target.hero == 0:
                reflected = round(amount * .4)
                amount -= reflected
                target.damage_target(reflected)
            elif target.hero == 1:
                amount = round(amount * .8)
            elif target.hero == 7:
                amount = round(amount * .75)
        dealt = self.damage_target(amount)
        if self.divine and self.hero == 5 and self.hp:
            self.hp = min(MAX_HP, self.hp + dealt // 2)
        self.sounds.append("hit")
        return True

    def move(self, direction, depth=0):
        self.direction = direction
        if self.hero == 6 and "divine" in self.times and self.pulses < DIVINE_TIME and self.age("divine")+1e-8 >= self.pulses+1:
            self.pulses += 1
            if self.hp:
                self.hp = min(MAX_HP, self.hp+6)
            if self.target.hp and self.target.age("corrode") <= 3+1e-8:
                self.damage_target(5)
        if self.age("strike") >= .8:
            self.chain = ""
        for key, value in self.cool.items():
            self.cool[key] = max(0, value - STEP) if value > STEP + 1e-9 else 0
        self.energy = min(100, self.energy + STEP * 16)
        if self.buffered and not self.cool["strike"]:
            attack, self.buffered = self.buffered, False
            self.act(attack)
        self.moving = bool(direction or depth)
        if self.age("step") < .22:
            velocity = 650 * self.step_dir
        elif self.age("dash") < .16:
            velocity = 1550 * self.facing
        else:
            if self.moving:
                self.run += STEP
            if direction:
                self.facing = direction
            speed = (420, 525, 375, 485, 405, 440, 425, 390, 475)[self.hero]
            if self.divine and self.hero == 1:
                speed *= 1.1
            if direction and depth:
                speed *= 2 ** -.5
            if self.crouching:
                speed *= .25
            velocity = speed * direction
            self.z = max(-90, min(90, self.z + depth * speed * .55 * STEP))
        self.x = max(100, min(1500, self.x + (velocity+self.recoil) * STEP))
        self.recoil *= .935
        if self.y or self.vy:
            self.y = max(0, self.y + self.vy * STEP - 1100 * STEP**2)
            self.vy = self.vy - 2200 * STEP if self.y else 0

    def update_effects(self):
        if self.diving:
            target = self.target
            if -32 <= (target.x-self.x)*self.attack_facing <= 224 and abs(self.y-target.y) < 112 and abs(self.z-target.z) <= 48:
                self.history = ""
                self.hit(STRIKE_DAMAGE[self.hero] + 10)
                self.diving = False
            elif not self.y:
                self.diving = False
        # Resolve both casts on the same tick, so simultaneous lightning can draw.
        if self.lightning:
            self.lightning = False
            self.hit(95 + self.bonus)
        for fx in self.effects[:]:
            kind, start, x, y, facing, z = fx
            age = self.clock - start
            if kind in PROJECTILES:
                speed, damage, height, high = PROJECTILES[kind]
                pos = x + facing * age * speed
                target = self.target
                if kind == "arrow" and self.divine and self.hero == 3:
                    high, damage = False, damage + 30
                if abs(z-target.z) <= 42 and abs(pos-target.x) < 49 and target.y < height and not (high and target.crouching):
                    if self.hit(damage + self.bonus) and kind == "quake" and target.hero is not None:
                        target.recoil = facing * 760
                elif 0 < pos < 1600:
                    continue
            elif age < (.65 if kind.isdigit() else .34):
                continue
            self.effects.remove(fx)

    @property
    def pose(self):
        if self.age("throw") < .22:
            return 14
        if self.age("step") < .22:
            return 10
        if self.age("power") < .32 and self.age("power") <= self.age("strike"):
            return (7, 7, 7, 6, 12, 7, 7, 7, 7)[self.hero]
        if self.diving or self.age("strike") < .21:
            return self.attack_pose
        if self.age("dash") < .16:
            return 1
        if self.y:
            return 5
        if self.crouching:
            return 8
        if self.moving:
            return 1 + int(self.run * (15, 18, 13, 17, 14, 16, 15, 14, 17)[self.hero]) % 4
        return 0


class Item:
    def __init__(self, kind, x, z, thrower=None):
        self.kind, self.x, self.z = kind, x, z
        self.owner = thrower if kind < len(HEROES) else None
        self.thrower = thrower
        self.vx = thrower.facing * 1250 if thrower else 0
        self.age = 0

    def reachable(self, f):
        return (not self.thrower and self.owner in (None, f) and not f.y
                and abs(self.x-f.x) <= 100 and abs(self.z-f.z) <= 45)

    def advance(self):
        if not self.thrower:
            return
        self.age += STEP
        self.x += self.vx * STEP
        target = self.thrower.target
        if abs(self.x-target.x) < 52 and abs(self.z-target.z) <= 40 and target.y < 115:
            self.thrower.move_name = WEAPONS[self.kind] + " throw"
            self.thrower.hit(62 if self.owner else 48)
        elif self.age < .72 and 100 < self.x < 1500:
            return
        self.x = max(100, min(1500, self.x))
        self.thrower = None


class Arena:
    def __init__(self, hero=0, rival=1, mode="training", stage=None, equipped=(False, False)):
        self.mode = mode
        self.locked = stage
        self.equipped = tuple(equipped)
        self.stage = stage if stage is not None else hero if mode == "training" else random.choice((hero, rival))
        self.score = [0, 0]
        self.new_round(hero, rival)

    def new_round(self, hero, rival):
        self.celebration = None
        self.round_number = sum(self.score)+1
        self.p1 = Fighter(hero, 458, 1)
        self.p2 = Fighter(None if self.mode == "training" else rival, TARGET, -1)
        self.p1.target, self.p2.target = self.p2, self.p1
        self.place_items()
        self.pending = 0
        self.think_at = .55
        self.ai_direction = self.ai_depth = 0

    def place_items(self):
        prop = {"ink": 11, "winter": 10}.get(SCENES[self.stage], 9)
        self.items = [Item(prop, 800, 0)]
        if prop != 9:
            self.items.extend([Item(9, 290, -64), Item(9, 1310, 64)])
        for f, armed in zip((self.p1, self.p2), self.equipped):
            f.weapon = f.hero if armed else None

    def interact(self, f):
        if self.winner is not None or f.y or f.age("throw") < .4 or f.age("step") < .22:
            return
        if f.weapon is None:
            for item in self.items:
                if item.reachable(f):
                    self.items.remove(item)
                    f.weapon = item.kind
                    f.sounds.append("swap")
                    return
        elif not f.cool["strike"]:
            self.items.append(Item(f.weapon, f.x, f.z, f))
            f.weapon = None
            f.attack_facing = f.facing
            f.chain = f.history = ""
            f.buffered = False
            f.times["throw"] = f.clock
            f.cool["strike"] = .4
            f.sounds.append("strike")

    def change_hero(self, name):
        if self.mode == "training" and name in HEROES and self.p1.hero != HEROES.index(name):
            self.p1.act(name)
            if self.locked is None:
                self.stage = self.p1.hero
            self.place_items()

    @property
    def champion(self):
        return self.score.index(2)+1 if 2 in self.score else None

    def finish_round(self, elapsed):
        result = self.winner
        if result is None:
            return
        if self.celebration is None:
            self.celebration = 0
            if result:
                self.score[result-1] += 1
                if self.locked is None:
                    self.stage = self.p1.hero if result == 1 else self.p2.hero
        self.celebration = min(VICTORY_TIME, self.celebration + elapsed)
        if self.celebration >= VICTORY_TIME and not self.champion:
            self.new_round(self.p1.hero, self.p2.hero)

    @property
    def winner(self):
        a, b = self.p1.hp, self.p2.hp
        if self.mode == "training" or (a and b):
            return None
        return 0 if a == b else (1 if a else 2)

    def think(self):
        bot = self.p2
        if bot.clock < self.think_at:
            return
        self.think_at = bot.clock + .18
        gap = self.p1.x - bot.x
        toward = 1 if gap > 0 else -1
        distance = abs(gap)
        self.ai_direction = toward if distance > 165 else 0
        bot.duck = False
        if bot.ready:
            bot.act("divine")
        dz = self.p1.z - bot.z
        self.ai_depth = (1 if dz > 0 else -1) if abs(dz) > 24 else 0
        if abs(dz) > 42:
            return
        if bot.age("dash") < .16 or bot.age("step") < .22:
            return
        bot.facing = toward
        if bot.weapon is None and any(item.reachable(bot) for item in self.items):
            self.interact(bot)
        if 300 < distance < 800 and bot.weapon is not None and bot.age("power") < 2:
            self.interact(bot)
        elif self.p1.chain and distance < 215 and bot.age("step") > 3.5:
            bot.act("step")
        elif distance < 190 and bot.age("strike") > (.31 if bot.chain else 1.05) and self.p1.y < 120:
            bot.duck = self.p1.crouching or (not bot.chain and bot.hits % 4 == 2)
            bot.act("kick" if bot.hits % 3 == 1 else "strike")
            self.ai_direction = 0 if bot.chain else -toward
        elif distance > 290 and bot.age("power") > 3.2 and self.p1.y < 80:
            bot.act("power")
        elif distance > 520 and bot.age("dash") > 2 and bot.age("power") > .45:
            bot.act("dash")
        elif 240 < distance < 480 and bot.age("jump") > 3 and self.p1.age("power") < .32:
            bot.act("jump")

    def advance(self, elapsed, direction, other=0, depth=0, other_depth=0):
        # Bound catch-up after a suspended tab, while preserving ordinary stalls.
        self.pending += min(.5, max(0, elapsed))
        a, b = self.p1, self.p2
        while self.pending + 1e-10 >= STEP and self.winner is None:
            self.pending -= STEP
            a.clock += STEP
            b.clock = a.clock
            if self.mode == "ai":
                self.think()
                other, other_depth = self.ai_direction, self.ai_depth
            a.move(direction, depth)
            if self.mode == "training":
                if not b.hp and b.age("hit") > .75:
                    b.hp = MAX_HP
                    a.combo, a.chain = 0, ""
                    b.times.pop("corrode", None)
            else:
                b.move(other, other_depth)
                # Jumping over an opponent swaps sides. Grounded fighters cannot overlap.
                if abs(a.x-b.x) < 134 and abs(a.y-b.y) < 118 and abs(a.z-b.z) < 48:
                    left, right = (a,b) if a.x <= b.x else (b,a)
                    left.x = max(100, min(1366, (left.x+right.x)/2-67))
                    right.x = left.x + 134
                if a.age("dash") >= .16:
                    a.facing = 1 if a.x <= b.x else -1
                if b.age("dash") >= .16:
                    b.facing = -1 if a.x <= b.x else 1
            a.update_effects()
            b.update_effects()
            for item in self.items:
                item.advance()

