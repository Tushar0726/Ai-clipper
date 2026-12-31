DUR = 18.0
def cues():  # 0: the tooth with the wire, 1: its neighbour, 2: the cheek
    # 0-5.6 s  poke after poke, each one sharper
    for i, t in enumerate((.3, 1.25, 2.6, 3.5, 4.25, 4.85)):
        snap(t, .75); put('accents', t, fade(bend(W['squeak'], [1.2+.08*i]*2)), .3); popp(t+.03, .45, 1.5); run(t-.25, t, 20, 45, .1, .3, 'ratchet3', 1.3, 1.6)
    for t, n, w, s, g in ((.33, 'ahah', 2, 1.15, .62), (1.28, 'aah', 0, 1.5, .55), (1.75, 'wee', 2, [1.6, 1.25], .36), (2.63, 'ahah', 2, 1.3, .6), (3.53, 'aah', 1, 1.6, .5), (3.6, 'gaspgirl', 2, 1.35, .45), (4.28, 'ahah', 0, 1.35, .55), (4.88, 'ahah', 2, 1.45, .66), (5.4, 'grunt2', 1, 1.2, .32)): tooth(t, n, w, s, g)
    # 5.9-8.7 s  the wax arrives and is kneaded soft
    popp(5.95, .95, .85); popp(5.97, .6, 1.1, 'cork'); put('accents', 6.0, fade(W['chime'][:int(1.7*SR)], .02, .8), .3); tooth(6.15, 'gaspgirl', 0, 1.2, .5); tooth(6.45, 'huh', 2, [1.3, 1.6], .46); tooth(6.8, 'oh', 1, 1.35, .4)
    for i in range(6): put('clicks', 7.05+.242*i, fade(bend(W['slime' if i % 2 else 'squelch'], [1.1+.05*i]*2)[:int(.3*SR)], .005, .08), .5, .2*(-1)**i)
    tooth(7.6, 'small', 1, 1.4, .34); tooth(8.2, 'ooh', 0, [1.7, 1.5, 1.9], .4)
    # 9.1-10.6 s  pressed on, three times
    for i, t in enumerate((9.15, 9.75, 10.35)): put('clicks', t-.03, fade(bend(W['squelch'], [.85-.05*i]*2), .003, .08), .85); put('clicks', t, fade(bend(W['slime2'], [1.0]*2)[int(.1*SR):int(.5*SR)], .005, .1), .55); thump(t, .4); tooth(t+.1, ('small', 'giggle9', 'quick')[i], (0, 1, 0)[i], 1.35, .4)
    # 11-12.5 s  bracing... nothing hurts
    tooth(11.0, 'gasp', 2, 1.4, .3); popp(11.34, .55, .7); popp(11.86, .35, .8); tooth(11.5, 'huh', 2, [1.2, 1.6], .48); tooth(11.98, 'wee', 2, [1.35, 1.0], .46)
    # 12.5-15 s  hearts and laughter
    for i in range(11): popp(12.55+.13*i, .32, 1.2+.07*i)
    for t, n, w, s, g in ((12.6, 'babylaugh', 2, 1.25, .55), (12.95, 'giggle8', 0, 1.3, .48), (13.45, 'childgiggle', 1, 1.2, .46), (13.75, 'babylaugh', 0, 1.4, .5), (14.35, 'excited', 1, 1.3, .42)): tooth(t, n, w, s, g)
    put('accents', 14.25, fade(W['chime'], .05, 1.), .26)
    popp(15.2, .7, 1.1); tooth(15.45, 'oh', 1, 1.35, .42); tooth(15.85, 'childgiggle', 0, 1.2, .44); snap(16.48, .8); put('accents', 16.52, fade(W['ding'][:int(.9*SR)], .001, .5), .28); tooth(16.75, 'babylaugh', 1, 1.35, .46); tooth(17.4, 'small', 0, 1.35, .34)
    # music, kept well under everything: sad, curious, hopeful, happy
    for i, (r, c) in enumerate(((45, (57, 60, 64)), (41, (57, 60, 65)), (40, (56, 59, 64)))):
        [note(i*2, m, .02, 'pad', 2.5) for m in c]; note(i*2, r, .05, 'bass', 1.2)
    tune(0, .5, [76, None, 72, 71, 69, None, 72, 71, 68, None, 71, None], .05, 'piano')
    tune(6, .25, [72, None, 76, 79, None, 76, None, 74, 72, None, 76, 81, None, 79], .06)
    for i, c in enumerate(((60, 64, 67), (57, 60, 65), (59, 62, 67))): [note(6+i*2, m, .018, 'pad', 2.5) for m in c]
    tune(9.5, .25, [69, 72, 77, None, 71, 74, 79, None, 74, 79, 83, None], .055, 'piano')
    for k in range(9):
        t = 12.5+k*.5; r, c = (((48, (72, 76, 79, 84)), (43, (71, 74, 79, 83)), (45, (72, 76, 81, 84)), (41, (72, 77, 81, 84)))[(k//2) % 4]); note(t, r, .08, 'bass'); [note(t+.125*j, m, .055) for j, m in enumerate(c)]; [note(t, m-12, .012, 'pad', 1.) for m in c[:3]] if k % 2 == 0 else None
    tune(17, .25, [84, 79, 76, 72], .06); note(17.45, 60, .05, 'piano', .5)
