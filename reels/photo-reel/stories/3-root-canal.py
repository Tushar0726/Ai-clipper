DUR = 17.45
def cues():  # 0: the sore tooth, 1: its right neighbour, 2: the others and the nerve
    for i, t in enumerate((.25, .9, 1.55, 2.2, 3.0, 3.6, 4.2, 4.8, 5.4, 5.9)): thump(t, .8); thump(t+.16, .5); (snap(t, .5), popp(t+.03, .35, 1.6)) if i < 4 else fx(t, 'squelch', .4, 0, .3, 1.1)
    voices((.28, 'ahah', 0, 1.3, .6), (.95, 'aah', 0, 1.5, .5), (1.6, 'gaspgirl', 1, 1.3, .42), (2.23, 'ahah', 0, 1.4, .58), (3.02, 'grunt2', 2, 1.6, .4), (3.62, 'aah', 0, 1.55, .5), (4.22, 'grunt4', 2, 1.6, .38), (4.82, 'ahah', 0, 1.3, .5), (5.45, 'huh', 1, [1.4, 1.2], .36))
    popp(2.42, .9, .85); popp(2.45, .5, 1.1, 'cork')
    # the turning file comes down and hooks the nerve
    fx(6.45, 'chime', .22, fi=.02, fo=.8); popp(6.42, .6, 1.2); voices((6.55, 'gaspgirl', 0, 1.25, .5), (6.95, 'oh', 1, 1.3, .36), (7.15, 'huh', 2, [1.8, 2.1], .34)); fx(6.6, 'motor', .16, 0, 2.5, [1.5, 2.1], .1, .2); fx(8.3, 'motor', .16, 0, 2.0, [1.8, 2.3], .05, .05)
    for i, t in enumerate((7.5, 8.1, 8.65, 9.15)): fx(t, 'squelch', .7, speed=.9+.08*i); fx(t+.03, 'squeak', .24, speed=1.1+.12*i); run(t, t+.3, 24, 50, .12, .32); thump(t, .4)
    voices((7.52, 'grunt1', 0, 1.35, .5), (8.12, 'grunt2', 0, 1.4, .54), (8.2, 'ooh', 2, [1.9, 2.2], .3), (8.67, 'grunt4', 0, 1.4, .54), (9.17, 'aah', 0, 1.6, .5))
    popp(8.65, .9, .85); popp(8.67, .6, 1., 'cork'); tooth(8.75, 'ahah', 2, 2.1, .36)
    popp(9.5, 1., .7); popp(9.52, .8, .8, 'cork'); thump(9.5, .7); fx(9.52, 'splash2', .4); voices((9.62, 'ahah', 2, 1.9, .4), (9.8, 'gaspgirl', 0, 1.2, .5), (10.15, 'huh', 1, [1.2, 1.6], .38))
    # rinsed, then filled
    fx(9.8, 'bubbles', .55, 0, 1.5, 1.2, .1, .3); fx(10.8, 'slime2', .5, 0, 1.2, [.8, 1.4], .05, .2); fx(10.9, 'bubbles', .22, 1.5, 2.6, [.9, 1.6], .1, .3); voices((11.0, 'ooh', 0, [1.2, 1.7], .42)); popp(11.9, .6, 1.4); fx(11.92, 'ding', .24, 0, .9, 1.1, .001, .5)
    voices((12.1, 'wee', 0, [1.4, .95], .52), (12.7, 'giggle8', 1, 1.3, .4)); laughs(12.15, 7); ending(13.3); bed(6.4, 12.0)
