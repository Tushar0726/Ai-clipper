DUR = 16.85
def cues():  # 0, 1: the two front teeth, 2: the ice cube and the others
    popp(.05, .8, .9); tooth(.12, 'giggle9', 2, 1.7, .36)
    for i, t in enumerate((.5, 1.35, 2.15)): snap(t, .8); fx(t, 'ding', .3, 0, .7, 1.7+.15*i, .001, .4); fx(t+.02, 'chime', .2, 0, 1., 1.6, .002, .5); popp(t+.03, .5, 1.6); thump(t, .5)
    voices((.53, 'ahah', 0, 1.35, .58), (.8, 'gaspgirl', 1, 1.3, .4), (1.38, 'aah', 1, 1.55, .52), (1.75, 'babylaugh', 2, 1.6, .3), (2.18, 'ahah', 0, 1.5, .6), (2.25, 'aah', 1, 1.6, .4))
    # shivering: chattering teeth
    t = 2.75
    while t < 5.0: click(t, .42, 'ratchet3', 1.2+.3*np.sin(t*9), .25*np.sin(t*31)); click(t+.03, .25, 'ratchet2', 1.4); t += .085 if int(t*3) % 3 else .11
    voices((2.85, 'huh', 0, [1.5, 1.3, 1.6, 1.3], .44), (3.3, 'giggle8', 2, 1.6, .28), (3.55, 'ooh', 1, [1.6, 1.3, 1.6], .42), (4.2, 'gasp', 0, 1.35, .4), (4.55, 'aah', 1, [1.5, 1.1], .4))
    # soothing paste
    popp(5.07, .95, .85); fx(5.1, 'chime', .3, fi=.02, fo=.9); voices((5.3, 'gaspgirl', 1, 1.2, .46), (5.6, 'oh', 0, 1.35, .38)); fx(5.9, 'slime2', .5, 0, 1.4, .85, .05, .1); fx(6.6, 'slime', .45, 0, 1.2, .9, .05, .1); fx(7.25, 'squelch', .5, 0, .4, .9)
    voices((6.2, 'giggle8', 2, 1.35, .34), (6.6, 'childgiggle', 0, 1.3, .42), (7.1, 'giggle9', 1, 1.35, .4), (7.95, 'wee', 0, [1.4, .95], .5), (8.2, 'wee', 1, [1.6, 1.1], .3))
    popp(8.72, .95, .75); fx(8.72, 'chime', .32, fi=.005, fo=1.); fx(8.75, 'bar', .16, 0, .8, 1.5, .02, .3); tooth(8.95, 'oh', 1, 1.3, .42); tooth(9.3, 'giggle9', 2, 1.6, .3)
    # the ice bounces off
    for i, t in enumerate((10.0, 10.55)): popp(t, .95, .75-.05*i); fx(t, 'ding', .34, 0, .9, .9+.2*i, .001, .5); thump(t, .7); snap(t+.02, .5)
    voices((10.05, 'huh', 2, [1.5, 1.9], .42), (10.3, 'small', 0, 1.35, .34), (10.62, 'ahah', 2, 1.7, .5)); fx(10.62, 'splash2', .4); [click(10.65+.06*i, .4, 'ratchet', 1.5) for i in range(7)]
    voices((10.95, 'babylaugh', 0, 1.3, .48), (11.4, 'childgiggle', 1, 1.25, .44), (11.9, 'excited', 2, 1.3, .38)); laughs(11.65, 8)
    ending(12.7); bed(5.0, 10.6, 1, 0)
