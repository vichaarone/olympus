from game.arena import Arena, HEROES, TARGET

for fps in (24, 30, 60, 120, 144):
    match = Arena()
    a = match.p1
    a.act("jump")
    for frame in range(fps):
        match.advance(1/fps, 1)
        if frame == fps//2:
            assert a.y > 100
    assert a.y == 0 and abs(a.x - 878) < .001
    a.act("strike")
    assert match.p2.hp == 600
    for _ in range(fps):
        match.advance(1/fps, 1)
    match.advance(.05, -1)
    a.act("strike")
    assert match.p2.hp == 561 and a.facing == -1 and a.pose == 15
    a.act("strike")
    assert a.hits == 1
    a.act("dash")
    for _ in range(fps):
        match.advance(1/fps, 0)
    assert a.x < TARGET and a.cool["dash"] == 0

for i, hero in enumerate(HEROES):
    match = Arena()
    a = match.p1
    a.act(hero)
    a.act("power")
    a.act("power")
    assert a.energy == 65 and a.hero == i
    for _ in range(60):
        match.advance(1/60, 0)
    assert match.p2.hp == 600 - (80, 70, 95, 76, 88, 85, 82, 89, 78)[i] and a.hits == 1
    for _ in range(90):
        match.advance(1/60, 0)
    assert a.cool["power"] == 0 and a.energy == 100
    a.hit(600)
    assert match.p2.hp == 0
    for _ in range(12):
        match.advance(.08, -1)
    assert match.p2.hp == 600 and a.x >= 100
match = Arena()
a = match.p1
a.act("left")
a.act("dash")
match.advance(.1, -1)
assert a.x < 458 and a.facing == -1
match = Arena()
a = match.p1
match.advance(.45, 1)
assert abs(a.x - 647) < .001
for _ in range(7):
    a.hit(95)
assert a.damage == 600
print("Movement, jump, dash, hits, cooldowns, powers and respawn passed.")

for fps in (30, 60, 144):
    duel = Arena(0, 1, "local")
    a, b = duel.p1, duel.p2
    a.act("power")
    b.act("power")
    for frame in range(fps):
        duel.advance(1/fps, 1, -1)
    assert (a.hp, b.hp) == (530, 520) and b.x - a.x >= 134
    a.act("strike")
    b.act("strike")
    assert (a.hp, b.hp) == (497, 481)
    a.act("zeus")
    assert a.hero == 0
    b.act("jump")
    duel.advance(.4, 0)
    a.act("strike")
    assert b.hp == 481
    for _ in range(24):
        duel.advance(.4, 1)
        if duel.winner:
            break
        a.act("strike")
    assert duel.winner == 1 and not b.hp
    duel.advance(.5, -1)
    assert not b.hp and duel.winner == 1

for rival in range(len(HEROES)):
    duel = Arena(0, rival, "ai")
    for _ in range(200):
        duel.advance(.1, 0)
    assert duel.winner == 2 and duel.p2.x < TARGET and duel.p2.hits > 2
    assert "strike" in duel.p2.times and "power" in duel.p2.times

duel = Arena(2, 2, "local")
for _ in range(7):
    duel.p1.act("power")
    duel.p2.act("power")
    for _ in range(5):
        duel.advance(.5, 0)
assert duel.winner == 0
duel = Arena(0, 2, "ai")
duel.p1.x = 1000
duel.p2.hp = 30
duel.think_at = 0
duel.p1.act("strike")
duel.p2.act("power")
duel.advance(.2, 0)
assert duel.winner == 1 and not duel.p2.lightning and not duel.p2.damage
print("Local duel, AI, simultaneous hits, hero lock, jump dodge, KO and draw passed.")

def close_duel():
    match = Arena(0, 1, "local")
    match.p1.x = 990
    return match

for fps in (24, 60, 144):
    match = close_duel()
    a,b = match.p1,match.p2
    for pose in (14,6,12):
        a.act("strike")
        assert a.pose == pose
        for _ in range(fps//3):
            match.advance(1/fps,0)
    assert a.combo == 3 and b.hp == 480 and b.x > TARGET+90
    match.advance(.5,0)
    a.act("strike")
    assert a.pose == 14 and not a.chain and b.hp == 480

match = close_duel()
a,b = match.p1,match.p2
b.duck = True
a.act("strike")
assert b.pose == 8 and b.hp == 600
match.advance(.3,0)
a.duck = True
a.act("kick")
assert a.pose == 9 and b.hp == 564
match.advance(.3,0)
b.act("step")
a.act("strike")
assert b.pose == 10 and b.hp == 564 and b.energy == 85
match.advance(.24,0)
assert b.x > TARGET+120 and b.facing == -1
b.act("step")
assert b.pose == 8
match = close_duel()
a,b = match.p1,match.p2
a.act("strike")
match.advance(.16,0)
a.act("strike")
match.advance(.12,0)
assert a.chain == "PP" and a.pose == 6
a.act("power")
match.advance(.2,0)
assert a.combo == 3 and a.damage == 170
print("Combo branches, knockback, buffering, crouch, sweep and sidestep passed.")

match = close_duel()
a,b = match.p1,match.p2
a.act("jump")
match.advance(.38,0)
a.act("strike")
assert a.pose == 13 and b.hp == 600
match.advance(.4,0)
assert a.y == 0 and b.hp == 560 and not a.diving
a.act("dash")
a.act("strike")
assert b.hp == 518 and a.last_hit == "Rush strike"

from game.pads import inputs
assert inputs(.2,.3,[False]*12) == set()
assert inputs(-.8,.7,[False,False,True]) == {"left","near","strike"}
assert inputs(0,0,[False]*4+[True]) == {"step"}
print("Dive contact, rush attack, gamepad dead zone and input mapping passed.")

for hero, finisher, damage in ((3, "Bow Breaker", 110), (4, "Gada Slam", 142), (5, "Solar Cleave", 129)):
    match = Arena(0, hero, "local")
    match.p1.x = 990
    for _ in range(3):
        match.p2.act("strike")
        match.advance(.3, 0)
    assert match.p2.last_hit == finisher and match.p2.damage == damage
    for dodge in ("duck", "jump", "step"):
        match = Arena(hero, 0, "local")
        match.p2.x = 590
        if dodge == "duck":
            match.p2.duck = True
        elif dodge == "jump":
            match.p2.act("jump")
            match.advance(.29, 0)
        else:
            match.p2.act("step")
            match.p1.x, match.p2.x = 1366, 1500
        match.p1.act("power")
        match.advance(.5, 0)
        connects = (hero == 4 and dodge == "duck") or (hero == 5 and dodge == "jump")
        assert bool(match.p1.hits) == connects, (hero, dodge)
print("Arjuna, Hanuman and Karna finishers and power counters passed.")

from game.arena import SIGNATURES, DIVINE_TIME

def run_for(game, seconds):
    for _ in range(round(60 * seconds)):
        game.advance(1/60, 0)

def awaken(i):
    match = Arena(i, 1, "local")
    f = match.p1
    f.hp = 240
    f.act("divine")
    assert not f.divine and not f.ready
    f.hp = 239
    assert f.ready
    f.act("divine")
    assert f.divine and not f.ready
    return match

for i, (keys, title) in enumerate(SIGNATURES):
    match = Arena(i)
    match.p1.x = 990
    for key in keys:
        match.p1.act("kick" if key=="K" else "strike")
        match.advance(.3, 0)
    assert match.p1.last_hit == title and match.p1.combo == 3
    match = awaken(i)
    run_for(match, DIVINE_TIME)
    match.p1.hp = 90
    match.p1.act("divine")
    assert not match.p1.divine and not match.p1.ready

match = awaken(0)
match.p2.hit(50)
assert (match.p1.hp, match.p2.hp) == (209,580)
match = awaken(1)
match.advance(.2,1)
match.p2.hit(50)
assert abs(match.p1.x-573.5) < .001 and match.p1.hp == 199
match = awaken(2)
for _ in range(3):
    match.p1.hit(10)
assert match.p2.hp == 535
match = awaken(3)
match.p2.duck = True
match.p1.act("power")
run_for(match,1)
assert match.p2.hp == 494
match = awaken(4)
match.p1.hit(40)
assert match.p2.hp == 544
match = awaken(5)
match.p1.hit(40)
assert match.p1.hp == 259
match = awaken(6)
match.p1.hit(40)
run_for(match,4)
assert match.p1.hp == 263 and match.p2.hp == 545
assert inputs(.5,-.7,[False]*12+[True]) == {"right","far","kick"}
print("Nine signature chains, strict threshold, duration, lockout and all Divine effects passed.")

match = close_duel()
match.advance(.4,0,0,-1,1)
assert (match.p1.z,match.p2.z) == (-90,90)
match.p1.act("strike")
match.p2.act("power")
match.advance(.5,1,-1)
assert match.p1.x > match.p2.x and match.p1.hp == match.p2.hp == 600
assert (match.p1.facing,match.p2.facing) == (-1,1)
match = Arena(0,4,"local")
match.p1.act("power")
match.advance(.35,0,0,0,1)
run_for(match,1)
assert match.p2.hp == 600
match = Arena(0,6,"ai")
match.p2.hp = 119
match.p1.z = 90
run_for(match,2)
assert match.p2.divine and abs(match.p2.z-90)<42 and match.p1.hp < 600
print("Four-way movement, crossovers, depth dodges and AI tracking passed.")

from game.arena import VICTORY_TIME, MAX_HP
duel = Arena(7, 8, "local", equipped=(True,False))
assert duel.stage in (7,8)
for result, score in ((0,[0,0]),(1,[1,0]),(2,[1,1]),(2,[1,2])):
    duel.p1.hp = 0 if result != 1 else 170
    duel.p2.hp = 0 if result != 2 else 170
    duel.finish_round(.1)
    duel.finish_round(.1)
    assert duel.score == score
    if result:
        assert duel.stage == (7 if result==1 else 8)
    duel.finish_round(VICTORY_TIME)
    if max(score) < 2:
        assert duel.p1.hp == duel.p2.hp == MAX_HP and duel.p1.weapon == 7
        assert duel.champion is None
assert duel.champion == 2 and duel.winner == 2
for stage in (0,9,10):
    duel = Arena(1,2,"local",stage)
    a,b = duel.p1,duel.p2
    assert a.weapon is b.weapon is None
    duel.interact(a)
    assert a.weapon is None
    a.x = 800
    duel.interact(a)
    kind = a.weapon
    assert kind == {0:9,9:11,10:10}[stage]
    duel.interact(a)
    assert a.weapon is None
    run_for(duel,.5)
    assert b.hp == MAX_HP-48
    duel.interact(b)
    assert b.weapon == kind
    b.hp = 0
    duel.finish_round(VICTORY_TIME)
    assert duel.stage == stage and duel.score == [1,0]
duel = Arena(0,8,"local",equipped=(True,False))
a,b = duel.p1,duel.p2
a.x = b.x - 245
a.act("strike")
assert a.damage == 39
run_for(duel,.3)
duel.interact(a)
run_for(duel,.6)
assert a.damage == 101 and a.weapon is None
duel.interact(b)
assert b.weapon is None
a.act("strike")
assert a.damage == 101
a.x = b.x - 134
duel.interact(a)
assert a.weapon == 0
match = awaken(7)
match.p2.hit(40)
assert match.p1.hp == 209
match.p1.hit(10)
assert match.p2.recoil > 0
match = awaken(8)
match.p1.hit(30)
assert match.p2.energy == 80 and match.p1.hp == 251
print("Round draws, best of three, stage lock, weapons, Thor and Anubis passed.")

