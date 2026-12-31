DUR = 17.85
def cues():  # 0, 1: the two front teeth with the leaf between them, 2: germs and the others
    for i in range(5): fx(.05+.07*i, 'squelch', .4, 0, .25, 1.3+.1*i, pan=.3*(-1)**i); popp(.06+.07*i, .3, 1.+.12*i)
    voices((.35, 'aah', 0, [1.3, 1.0], .5), (.85, 'huh', 1, [1.5, 1.1], .44), (1.35, 'gasp', 0, 1.3, .36))
    for i in range(8): fx(2.05+.2*i, 'squeak2', .26, 0, .2, 1.2+.05*i, pan=.4*(-1)**i); click(2.05+.2*i, .3); click(2.13+.2*i, .25) # shaking it off
    voices((2.15, 'grunt1', 0, 1.4, .46), (2.7, 'grunt4', 1, 1.4, .46), (3.2, 'grunt2', 0, 1.35, .46))
    for i in range(3): popp(3.77+.16*i, .6, 1.3+.2*i); tooth(3.85+.2*i, ('quick', 'giggle9', 'small')[i], 2, (1.9, 1.8, 2.0)[i], .34)
    voices((4.3, 'gaspgirl', 0, 1.3, .46), (4.75, 'ooh', 1, [1.5, 1.2], .4))
    popp(5.12, .95, .85); fx(5.15, 'chime', .28, fi=.02, fo=.8); voices((5.35, 'gaspgirl', 1, 1.2, .46), (5.55, 'ahah', 2, 2.0, .28))
    # water jet, bit by bit
    fx(5.9, 'splash', .4, 0, 1.6, .8, .05, .3); fx(6.9, 'bubbles', .45, 0, 3.4, 1.3, .1, .3); fx(7.3, 'splash', .38, 0, 1.6, .9, .05, .3); fx(8.2, 'splash', .4, 0, 1.6, .85, .05, .3); fx(9.0, 'splash', .35, 0, 1., 1., .05, .3); popp(9.77, .8, 1.); fx(9.95, 'squeak', .2, 0, .4, [1.1, 1.6])
    for i, t in enumerate((6.7, 7.6, 8.8, 9.6)): popp(t, .75, 1.+.12*i); popp(t+.01, .4, 1.2, 'cork'); fx(t+.02, 'splash2', .22)
    voices((6.1, 'childgiggle', 2, 1.3, .36), (7.05, 'giggle8', 0, 1.35, .4), (7.55, 'ahah', 2, 2.1, .3), (8.15, 'giggle9', 1, 1.3, .4), (8.75, 'ahah', 2, 1.9, .3), (9.3, 'babylaugh', 2, 1.35, .36))
    for i, t in enumerate((10.3, 10.85, 11.3)): fx(t, 'squeak', .36, speed=1.+.15*i); snap(t, .5); run(t, t+.35, 22, 50, .12, .34); thump(t, .4)
    voices((10.32, 'grunt1', 0, 1.35, .52), (10.87, 'grunt2', 1, 1.4, .54), (11.32, 'aah', 0, 1.6, .5)); popp(11.7, 1., .7); popp(11.72, .8, .8, 'cork'); thump(11.7, .6); voices((11.78, 'ahah', 2, 2.1, .32), (11.9, 'excited', 0, 1.3, .46))
    fx(12.3, 'splash', .7, speed=.95, fi=.03, fo=.4); fx(12.45, 'bubbles', .35, 0, 1.2, 1.3, .1, .3); voices((12.5, 'wee', 1, 1.4, .42), (12.85, 'childgiggle', 0, 1.25, .44)); fx(13.15, 'ding', .22, 0, .9, 1.2, .001, .5); tooth(13.25, 'wee', 0, [1.3, 1.0], .4)
    ending(13.7); bed(5.1, 11.7, 2, 1)
