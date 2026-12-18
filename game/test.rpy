testcase training_smoke:
    pause .6
    $ assert renpy.get_screen("training")
    $ assert renpy.get_screen_variable("arena_view", screen="training").setup
    keysym "K_SPACE"
    keysym "K_3"
    pause .2
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.hero == 2
    keysym "K_e"
    pause .3
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.damage == 95
    keysym "K_r"
    pause .2
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.damage == 0
    $ assert not config.keymap["screenshot"]
    keysym "K_c"
    pause .3
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.x < 350
    keysym "K_r"
    pause .1
    keysym "K_v"
    pause .15
    $ assert renpy.get_screen_variable("arena_view", screen="training").setup
    keysym "K_TAB"
    keysym "K_RETURN"
    pause 1.9
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.mode == "local"
    keysym "K_k"
    pause .8
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.hp == 530
    keysym "K_e"
    pause .2
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p2.hp == 505
    keysym "K_p"
    keysym "K_t"
    keysym "K_m"
    pause .1
    $ view = renpy.get_screen_variable("arena_view", screen="training")
    $ assert view.paused and view.slow and view.muted
    keysym "K_t"
    keysym "K_m"
    keysym "K_p"
    pause .15
    $ assert not view.paused and not view.muted and not view.slow
    keysym "K_r"
    pause .2
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.hp == 600
    keysym "K_v"
    keysym "K_TAB"
    keysym "K_RETURN"
    pause 3.2
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.mode == "ai"
    $ assert renpy.get_screen_variable("arena_view", screen="training").match.p1.hp < 600
    keysym "K_v"
    keysym "K_4"
    keysym "K_MINUS"
    pause .15
    $ assert (view.first, view.rival) == (3, 4)
    keysym "K_TAB"
    keysym "K_RETURN"
    pause 1.8
    keysym "K_e"
    keysym "K_k"
    pause 1.2
    $ assert (view.match.p1.hp, view.match.p2.hp) == (512, 524)
    keysym "K_v"
    keysym "K_5"
    keysym "K_EQUALS"
    pause .15
    $ assert (view.first, view.rival) == (4, 5)
    keysym "K_6"
    keysym "K_0"
    pause .15
    $ assert (view.first, view.rival) == (5, 3)
    keysym "K_z"
    keysym "K_b"
    pause .15
    $ assert (view.first, view.rival) == (6, 6)
    keysym "K_g"
    pause .1
    $ assert view.guide == 6
    keysym "K_g"
    $ view.act("training")
    keysym "K_g"
    keysym "K_e"
    pause .15
    $ assert view.match.p1.ready and view.match.p1.x == 980
    python:
        view.act("duck")
        view.act("power")
    pause .2
    $ assert view.match.p1.divine
    keysym "K_f"
    pause .12
    $ assert view.match.p1.hits == 1
    keysym "K_v"
    keysym "K_y"
    keysym "K_RIGHTBRACKET"
    keysym "K_w"
    keysym "K_n"
    keysym "K_RETURN"
    pause 1.7
    $ assert (view.match.p1.hero,view.match.p2.hero,view.match.stage) == (7,8,10)
    $ assert view.match.p1.weapon == 7
    keysym "K_n"
    pause .8
    $ assert view.match.p1.weapon is None and view.match.p2.hp == 538
    $ view.match.p2.hp = 0
    pause .3
    $ assert view.match.score == [1,0] and view.match.stage == 10
    pause 2.7
    $ assert view.match.round_number == 2 and view.match.p1.weapon == 7
    $ view.match.p2.hp = 0
    pause 2.9
    $ assert view.match.champion == 1 and view.match.stage == 10
    keysym "K_RETURN"
    pause .2
    $ assert view.match.score == [0,0]

