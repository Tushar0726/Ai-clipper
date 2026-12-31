# The story is written on a 30 s clock and played in 19 s: [story second, reel second].
KNOTS = [[0, 0], [2, 1.6], [4, 2.95], [4.6, 3.35], [6.8, 5.2], [7.2, 5.5], [11, 8.2], [15, 10.1], [17.5, 11.75], [17.95, 12.2], [19, 13.0], [23, 15.4], [27, 17.2], [30, 19.0]]
DUR = 19.0
def cues():
    # 0-2 s  the gap: small, sad noises
    tooth(.12, 'aah', 0, [1.25, 1.0], .5); tooth(.85, 'wee', 1, [1.7, 1.35, 1.2], .42)
    for t in (.45, .8, 1.35, 1.72): click(t, .16, 'ratchet3', 1.5, rng.uniform(-.4, .4))
    # 2-4 s  the chain drops in
    popp(2.05, .75, 1.1); run(2.12, 2.75, 30, 12, .22, .06, 'ratchet3', 1.5, 1.2); tooth(2.28, 'gaspgirl', 0, 1.2, .55); tooth(2.85, 'huh', 1, [1.25, 1.5], .5)
    for i in range(10): click(2.9+.07*i, .28, 'ratchet3', 1.2+.06*i, -.6+.13*i)
    tooth(3.5, 'oh', 2, 1.35, .3); run(3.75, 4.6, 14, 26, .16, .22, 'ratchet3', 1.3, 1.2)
    # 4-7 s  each ring is worked over a bracket
    run(4.6, 6.75, 26, 30, .2, .26, 'ratchet3', 1.15, 1.25)
    for i in range(10): snap(4.75+.2*i, .62, -.6+.13*i); rub(4.62+.2*i, .14, .16)
    for t, n, w, s in ((4.8, 'grunt2', 2, 1.5), (5.28, 'small', 2, 1.45), (5.62, 'grunt1', 0, 1.35), (5.86, 'huh', 1, 1.5), (6.3, 'grunt4', 2, 1.6)): tooth(t, n, w, s, .36)
    snap(6.8, .5, .5)
    # 7-11 s  five pulls, each one tightening
    for i in range(5):
        a = 7.2+.76*i; run(a, a+.58, 16+2*i, 34+3*i, .16, .5, 'ratchet2', .95+.04*i, 1.15+.06*i); rub(a, .6, .34+.04*i, .7+.05*i, 1.3+.08*i); snap(a+.6, .55)
        tooth(a+.1, ('grunt1', 'grunt4', 'grunt2', 'grunt1', 'grunt4')[i], i % 2, 1.15+.06*i, .62)
    # 11-15 s  it is working: a surprised "ooh", then content
    tooth(11.2, 'ooh', 0, [1.5, 1.15, 1.4], .55); run(11.3, 13.0, 10, 12, .2, .22, 'ratchet3', 1.2, 1.2); run(13.2, 14.9, 10, 18, .2, .28, 'ratchet3', 1.2, 1.3); tooth(14.3, 'giggle9', 1, 1.25, .4)
    # 15-18 s  the last pull, then a held breath
    for i in range(4):
        a = 15+.625*i; run(a, a+.52, 22+5*i, 42+7*i, .22+.05*i, .5+.08*i, 'ratchet2', 1+.08*i, 1.25+.1*i); rub(a, .55, .4+.06*i, .8+.1*i, 1.4+.15*i); tooth(a+.05, ('grunt4', 'grunt1', 'aah', 'grunt1')[i], i % 2, 1.2+.09*i, .66)
    tooth(17.52, 'gasp', 0, 1.35, .3)
    popp(17.95, 1., .8, 'cork'); popp(17.95, .8, .95); thump(17.95, .7); snap(17.96, .6); put('accents', 18.0, fade(W['ding'], .001, .5), .34)
    tooth(18.15, 'gaspgirl', 1, 1.25, .45); tooth(18.45, 'oh', 0, 1.3, .45)
    # 19-23 s  laughter
    popp(19.0, .6, 1.2); popp(19.08, .55, 1.4)
    for i in range(34): click(19.2+rng.uniform(0, 3.2), .06, 'ratchet3', rng.uniform(1.6, 2.2), rng.uniform(-.8, .8))
    for t, n, w, s, g in ((19.12, 'babylaugh', 0, 1.25, .55), (19.45, 'giggle8', 1, 1.3, .5), (20.15, 'childgiggle', 0, 1.15, .5), (20.75, 'babylaugh', 1, 1.4, .52), (21.3, 'giggle', 0, 1.35, .48), (22.35, 'babylaugh', 0, 1.32, .5)): tooth(t, n, w, s, g)
    # 23-27 s  the shine runs along the row, every tooth hops
    put('accents', 23.25, fade(W['chime'], .05, 1.), .3)
    for i in range(10): popp(23.35+.17*i, .3, 1.5+.07*i); popp(25.2+.12*i, .3, 1.5+.07*i)
    for t, n, w, s, g in ((23.4, 'small', 2, 1.4, .34), (24.0, 'excited', 0, 1.3, .44), (25.7, 'babylaugh', 0, 1.35, .48), (26.3, 'giggle8', 1, 1.35, .4)): tooth(t, n, w, s, g)
    # 27-30 s  end card
    popp(27.2, .7, 1.1); tooth(27.45, 'oh', 1, 1.35, .42); tooth(27.8, 'childgiggle', 0, 1.2, .46); snap(28.48, .8); put('accents', 28.52, fade(W['ding'][:int(.9*SR)], .001, .5), .28); tooth(28.7, 'babylaugh', 1, 1.35, .46); tooth(29.25, 'small', 0, 1.35, .36)
    for t in (29.0, 29.2, 29.45, 29.7): click(t, .07, 'ratchet3', 1.5)
