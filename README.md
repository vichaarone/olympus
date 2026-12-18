# Olympus · Training Grounds

[Play Olympus in a browser](https://olympus-training-grounds-vm.cuddlyspoonbill5.chatgpt.site)

The `v1` tag marks the first GitHub release of Olympus. It contains game build 1.5, with nine playable heroes, eleven stages, training, local multiplayer and AI duels.

![Champion selection](Preview-Roster.png)

This is a single-screen Ren’Py 8.6.2 movement and combat sandbox. The same simulation runs on desktop and in the web export. The dummy stands still, flashes on impact and recovers after 0.75 game seconds at zero health. Damage counts only health removed. Use R for a fresh comparison.

## Learn a hero

Press **G** or click **Moves**. Choose a hero with the portraits or Left and Right. Tab switches between the two control layouts. During a duel, opening Moves freezes the round, including Divine timers. Close with G, Escape or the × button.

In training, **Practice** starts a fresh close-range session. **Try Divine** starts at 239 HP. Hold X and tap E to transform. Training always uses Player 1 controls. The dummy stands at center depth. Return to its line if you step behind it. R resets the arena.

## Duel and controls

The game opens on the roster. Hover over a portrait to see the hero’s mythology, role, Divine form, power and exclusive weapon. Click the left or right grid to select. P1 uses 1–6, Z, Y and U. The rival uses 7, 8, 9, 0, minus, equals, B and the two bracket keys. Both sides can choose the same fighter. Tab changes mode. Press Enter to fight or Space to train. V reopens setup.

Fighters have 600 HP and 100 stamina. The first player to win two rounds wins the match. A double knockout replays the round without a point. The winner ascends into peak form and descends before the next round starts. Health, Divine mode, stamina and chosen equipment reset each round. R resets the whole match.

**Auto** picks one of the two home stages at random, then changes to the winner’s home stage after a knockout. Training uses the selected hero’s stage. W and S or the stage arrows cycle through all eleven stages and Auto. A manual selection locks the stage for the match, including transformations. Ink & Ash uses a monochrome landscape and bamboo. Frostkeep has falling snow and an ice club.

## Weapons

Each player starts with fists unless they equip their exclusive weapon on the roster. Press N for P1 or period for the rival to toggle equipment. All arenas have a shared prop at center depth. The two special arenas also have oak sticks near the corners.

In combat the same key picks up an item within reach or throws a held one. Punch while armed to gain 52 extra pixels of reach and 9 extra damage with an exclusive weapon or 6 with a shared prop. Throws deal 62 or 48 base damage respectively. An item lands on contact or at the end of its flight. Until you collect another item you fight with fists. Only the original owner can recover their exclusive weapon. Powers are available regardless of equipment. Switching heroes in training resets items.

## Controls

| Action | Player 1 | Player 2 | DualSense |
| --- | --- | --- | --- |
| Move across the arena | A / D | Left / Right | Stick horizontal |
| Move into the background or foreground | W / S | Up / Down | Stick vertical |
| Jump | Space | O | Cross |
| Crouch | Hold X | Hold U | D-pad down |
| Punch | Q | J | Square |
| Kick | F | H | R2 |
| Power | E | K | Triangle |
| Dash | Shift | L | Circle |
| Sidestep | C | I | L1 |
| Divine | X + E | U + K | D-pad down + Triangle |
| Move list | G | G | L3 |
| Grab or throw | N | Period | L2 |

Moving in depth can dodge strikes and projectiles or let you cross behind a rival. Fighters turn toward their opponent in duels. Zeus targets lightning directly. A sidestep avoids hits for its first 0.18 seconds.

## Attacks and combinations

Hold toward the enemy and punch for an uppercut or kick for a side kick. Crouch and punch low or kick to sweep. Jump then kick to dive, or dash then punch to rush. A missed melee attack breaks the chain. Land follow-ups within 0.8 seconds and try about a third of a second between taps.

In the table, P means punch and K means kick. PPP lands a weapon finisher. PP then power adds 25 damage. Each hero also has a signature three-hit sequence.

| Hero | Home | Power | PPP | Signature |
| --- | --- | --- | --- | --- |
| Athena | Owl Sanctuary | Aegis | Shield Breaker | PPK · Owl Talon |
| Hermes | Windward Pass | Whirlwind | Gale Kick | PKP · Wind Cutter |
| Zeus | Storm Throne | Thunder | Titan Smash | KPP · Storm Hammer |
| Arjuna | Indraprastha | Sky Arrow | Bow Breaker | KPK · Crescent Bow |
| Hanuman | Kishkindha | Quake | Gada Slam | KKP · Mountain Fist |
| Karna | Anga | Sun Disc | Solar Cleave | PKK · Sun Wheel |
| Shiva | Kailash | Trident | Trident Fall | KKK · Tandava |
| Thor | Fjord Hall | Storm Rune | Sky Splitter | KPP · Fjord Crash |
| Anubis | Duat | Soul Seal | Final Verdict | PKP · Soul Bind |

## Divine mode

Below 240 HP, hold crouch then press power. The gold ready prompt also accepts a click. This works once per round for eight game seconds. On Auto, Celestial Eclipse replaces the home stage while either fighter is transformed. A manual stage stays in place. The forms and effects are fictional game designs.

| Hero | Form | Effect |
| --- | --- | --- |
| Athena | Mirror Aegis | Absorbs 40% of hits and reflects the absorbed amount |
| Hermes | Winged Dawn | Moves 10% faster and takes 20% less damage |
| Zeus | Tempest King | Every third hit adds 35 lightning damage |
| Arjuna | Astral Archer | Sky Arrow hits crouching rivals and deals 30 more damage |
| Hanuman | Mountain Bearer | Each hit deals 25% more damage plus 6 |
| Karna | Sun Incarnate | Recovers half of damage dealt |
| Shiva | Nataraja | Heals 6 HP each second. Hits corrode enemies for 5 HP per second for up to three seconds during the form |
| Thor | Stormheart | Takes 25% less damage and adds knockback to each hit |
| Anubis | Soul Keeper | Drains 20 enemy stamina and restores 12 HP per hit |

## DualSense and options

Connect via USB or Bluetooth and press a controller button. Use HTTPS or localhost. The first standard gamepad takes P1. Use a second gamepad or the P2 keyboard controls for local duels. R1 opens setup. Left and right select your hero, L1 and R1 select the rival, Square changes mode, Cross starts and Triangle starts training. In setup D-pad up and down change stage, L2 toggles P1 equipment and R2 toggles the rival’s equipment. In training D-pad up cycles heroes. In Moves use Square to switch layouts, Cross for Practice and Triangle for Try Divine.

P, Escape or Options pauses. T toggles half speed, M toggles audio and R resets. The screenshot shortcut remains disabled.

## Develop

Open this project's parent directory as the projects directory in Ren’Py Launcher and select Olympus. The entry point is game/script.rpy. It handles input, drawing, sound and the pause screen. Edit game/arena.py to tune speed, gravity, costs, cooldowns and damage. The first seven characters have separate armed and unarmed frames. Frames 0–7 cover idle, running, jump, strike and cast. Frames 8–13 cover crouch, sweep, sidestep, high kick, overhead slam and dive kick. Frames 14–17 cover new punches and side kick. Frame 18 is the peak stance. Frames 19–26 are unarmed variations. Thor and Anubis use unarmed poses with separate weapon artwork. Controller polling and mapping are in game/pads.py.

Run `python3 -B test_arena.py` from the project directory for deterministic movement, local duel and AI combat checks. Run `renpy.sh /path/to/Olympus test training_smoke` from the SDK to exercise the game window.

## Web build

The included web export is ready to serve over HTTP. From the repository root, run `python3 -m http.server 8764 --bind 127.0.0.1 --directory web/dist` and open [the local game](http://127.0.0.1:8764/). Opening index.html directly from disk will not load the WebAssembly runtime.

To rebuild, use Web in the launcher with the matching web support package. The included export has custom loading text, canvas accessibility text and a hidden save menu in index.html. With the same SDK, run `python3.12 web/package.py /path/to/export/game.zip` from the repository root. This replaces `web/dist/game.zip` with the compiled player and preserves the custom HTML. Serve only `web/dist`. A browser build still exposes game assets and recoverable bytecode. When upgrading the engine, generate a fresh export and reapply the page changes.

## Credits

The original character sheets, equipment, dummy and terrace were made with built-in ImageGen. See Art.md for the prompts. The HUD graphics and sound effects were generated locally. Cinzel is distributed under the SIL Open Font License in game/OFL.txt. The web export includes the Ren’Py runtime and license.
