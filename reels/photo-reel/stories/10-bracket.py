DUR = 17.35
def cues():  # 1: the tooth that loses its bracket, 0: its left neighbour, 2: nut, bracket and others
    popp(.03, .8, .8); tooth(.1, 'giggle9', 2, 1.4, .38)
    for i, t in enumerate((.55, 1.1)): snap(t, .95); thump(t, .9); fx(t, 'abrasive', .3, 0, .2, .9); [click(t+.03*j, .45, 'ratchet', .8+.1*j) for j in range(4)]
    voices((.58, 'grunt1', 1, 1.4, .48), (1.14, 'ahah', 1, 1.3, .62)); popp(1.12, 1., .75); popp(1.13, .7, 1., 'cork'); fx(1.14, 'ding', .3, 0, .9, .8, .001, .5); fx(1.16, 'bar', .22, 0, 1.0, [1.8, 1.2], .003, .4)
    voices((1.3, 'aah', 2, 1.9, .34), (1.75, 'gaspgirl', 0, 1.25, .46), (2.2, 'aah', 1, [1.5, 1.05], .5), (2.8, 'huh', 2, [2.0, 1.5], .34), (3.15, 'ooh', 1, [1.4, 1.0], .44), (3.75, 'gasp', 0, 1.25, .36), (4.1, 'aah', 1, [1.3, .9], .42)); [fx(1.9+.45*i, 'squeak2', .1, 0, .25, 1.6) for i in range(5)]
    # tweezers, glue, press
    popp(4.67, .95, .85); fx(4.7, 'chime', .28, fi=.02, fo=.8); snap(5.02, .55); voices((4.85, 'gaspgirl', 1, 1.2, .44), (5.1, 'oh', 2, 1.8, .32)); popp(5.32, .5, 1.2); fx(5.55, 'slime2', .5, 0, .9, 1.1, .03, .1); voices((5.7, 'childgiggle', 1, 1.35, .44), (6.25, 'giggle8', 1, 1.45, .38), (6.8, 'huh', 0, [1.2, 1.6], .38))
    fx(7.0, 'squeak', .16, 0, .35, [1., 1.7]); fx(7.33, 'squelch', .85, speed=.85); snap(7.35, .9); popp(7.36, .7, .9); thump(7.35, .6); voices((7.42, 'grunt2', 1, 1.4, .48), (7.8, 'small', 1, 1.4, .4), (7.9, 'giggle9', 2, 1.8, .28))
    # light
    popp(8.07, .55, 1.2); click(8.28, .5); [fx(8.3+.2*i, 'ding', .1, 0, .3, 1.5+.06*i, .002, .2) for i in range(6)]; fx(8.3, 'bubbles', .14, 0, 1.5, [1.6, 2.2], .1, .3); voices((8.55, 'wee', 1, [1.35, 1.0], .46)); fx(9.5, 'chime', .3, fi=.01, fo=.8); popp(9.52, .5, 1.5)
    # strong again
    for i in range(4): click(9.7+.24*i, .45, 'ratchet'); fx(9.7+.24*i, 'squeak', .12, 0, .2, 1.1+.08*i)
    voices((9.65, 'grunt1', 1, 1.3, .46), (10.15, 'grunt4', 1, 1.35, .46), (10.4, 'excited', 0, 1.3, .36)); popp(10.62, .8, .8); voices((10.75, 'giggle9', 2, 1.4, .36), (10.95, 'gasp', 0, 1.4, .36))
    snap(11.35, .95); thump(11.35, .9); popp(11.36, 1., .7); [click(11.38+.03*j, .5, 'ratchet', .7+.08*j) for j in range(9)]; voices((11.42, 'ahah', 2, 1.55, .5), (11.8, 'babylaugh', 1, 1.3, .48), (12.2, 'childgiggle', 0, 1.25, .42)); laughs(12.15, 8)
    ending(13.2); bed(4.6, 11.35, 4, 2)
