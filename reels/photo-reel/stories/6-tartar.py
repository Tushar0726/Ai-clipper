DUR = 17.55
def cues():  # 0, 1: the two front teeth, 2: germs and the others
    for i, t in enumerate((.3, .8, 1.3, 1.8)): fx(t, 'slime' if i % 2 else 'squelch', .5, 0, .4, .8+.1*i); fx(t+.05, 'abrasive', .22, 0, .3, .8); popp(t, .35, .8+.1*i)
    voices((.25, 'aah', 0, [1.25, .95], .5), (.95, 'huh', 1, [1.4, 1.0], .44), (1.1, 'giggle9', 2, 1.9, .3), (1.55, 'ahah', 2, 2.0, .28), (1.85, 'gasp', 0, 1.25, .4), (2.6, 'ooh', 1, [1.4, 1.0], .42), (3.1, 'babylaugh', 2, 1.9, .28), (3.4, 'aah', 0, [1.4, 1.05], .42), (4.1, 'huh', 1, [1.3, 1.0], .4))
    for t in (2.8, 3.5, 4.2): thump(t, .55); thump(t+.16, .35)
    popp(4.92, .95, .85); fx(4.95, 'chime', .28, fi=.02, fo=.8); voices((5.1, 'gaspgirl', 0, 1.2, .46), (5.4, 'ahah', 2, 2.1, .3))
    # scraping: tooth by tooth, chunk by chunk
    for i, (t, d) in enumerate(((5.9, .95), (7.0, 1.35), (8.5, 1.2), (9.8, .85))):
        fx(t, 'motor', .1, 0, d*1.8, 1.8, .05, .08); fx(t, 'abrasive', .3, .1, .1+d*1.1, 1.1+.06*i, .02, .05, kind='clicks')
        for j, v in enumerate((.12, .34, .56, .78, .96)): c = t+d*v; snap(c, .72, .2*(-1)**j); click(c+.05, .4); popp(c+.01, .3, 1.3+.1*j)
    voices((5.95, 'grunt1', 2, 1.6, .36), (6.42, 'ahah', 2, 2.0, .3), (6.55, 'giggle8', 2, 1.4, .34), (7.05, 'grunt2', 0, 1.35, .48), (7.55, 'childgiggle', 0, 1.35, .4), (7.77, 'ahah', 2, 2.2, .3), (8.1, 'grunt4', 0, 1.4, .42), (8.55, 'grunt1', 1, 1.45, .46), (9.0, 'giggle9', 1, 1.35, .42), (9.12, 'ahah', 2, 2.0, .3), (9.5, 'babylaugh', 0, 1.35, .36), (10.27, 'ahah', 2, 2.2, .3))
    fx(11.0, 'splash', .7, fi=.03, fo=.4); fx(11.15, 'bubbles', .35, 0, 1.2, 1.3, .1, .3); voices((11.15, 'excited', 1, 1.3, .4), (11.6, 'childgiggle', 0, 1.25, .44)); [fx(11.75+.16*i, 'ding', .15, 0, .6, 1.+.12*i, .001, .4) for i in range(5)]; tooth(12.1, 'wee', 1, [1.4, 1.0], .46); laughs(12.45, 7)
    ending(13.4); bed(4.9, 11.0, 3, 1)
