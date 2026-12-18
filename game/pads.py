"""DualSense via standard browser gamepads or Ren'Py's SDL controllers."""
import json

# Browser standard order, with SDL's equivalent button indices for desktop.
BUTTONS = ("jump", "dash", "strike", "power", "step", "setup", "pause",
           "cycle", "duck", "left", "right", "guide", "kick", "item")
SDL = (0, 1, 2, 3, 9, 10, 6, 11, 12, 13, 14, 7)
WEB = """(() => {
    try {
        const pads = Array.from(navigator.getGamepads?.() || []);
        return JSON.stringify(pads.filter(p => p && p.connected && p.mapping === 'standard')
            .map(p => [p.index, p.axes[0] || 0, p.axes[1] || 0,
                [0,1,2,3,4,5,9,12,13,14,15,10,7,6].map(i => !!p.buttons[i]?.pressed)]));
    } catch (e) {
        if (e.name === 'SecurityError') return '[]';
        throw e;
    }
})()"""


def read_pads(web):
    if web:
        import emscripten
        return json.loads(emscripten.run_script_string(WEB))
    from renpy.display.controller import controllers
    return [(pad.instance_id, pad.get_axis(0)/32768, pad.get_axis(1)/32768,
             [pad.get_button(i) for i in SDL] + [pad.get_axis(5) > 14000, pad.get_axis(4) > 14000])
            for pad in controllers.values() if pad.get_init()]


def inputs(x, y, buttons):
    down = {name for name, pressed in zip(BUTTONS, buttons) if pressed}
    if abs(x) > .42:
        down.add("right" if x > 0 else "left")
    if abs(y) > .48:
        down.add("near" if y > 0 else "far")
    return down

