DUR = 16.85
def cues():  # 0, 1: the two front teeth, 2: the others
    voices((.15, 'huh', 0, [1.2, .85], .46), (.85, 'wee', 1, [1.1, .8], .4), (1.5, 'ooh', 2, [1.2, .9], .34), (1.95, 'aah', 0, [1.1, .85], .38)); fx(.6, 'squeak2', .1, 0, .3, .7); fx(1.7, 'squeak2', .1, 0, .3, .65)
    popp(2.56, 1., .8); fx(2.56, 'chime', .34, fi=.005, fo=1.); [popp(2.62+.05*i, .34, 1.+.1*i) for i in range(10)]; voices((2.75, 'gaspgirl', 0, 1.2, .5), (3.1, 'excited', 1, 1.3, .44), (3.6, 'babylaugh', 2, 1.35, .38), (4.05, 'oh', 0, 1.35, .38))
    for i, (w, t) in enumerate(((0, 4.6), (1, 5.35), (2, 6.05), (2, 6.65), (2, 7.15), (2, 7.55), (2, 7.9), (2, 8.2), (2, 8.45), (2, 8.65))):
        p = .12*i; fx(t-.3, 'squeak', .2, 0, .3, [1.0+p*.4, 1.8+p*.4], .02, .02); snap(t, .85, (0, .2, -.3, .3, -.4, .4, -.5, .5, -.6, .6)[i]); popp(t+.01, .55, .85+p); fx(t+.02, 'ding', .16, 0, .6, 2**((0, 2, 4, 5, 7, 9, 11, 12, 14, 16)[i]/12), .001, .4)
        if i < 7: tooth(t+.03, ('grunt1', 'grunt2', 'quick', 'grunt4', 'quick', 'small', 'quick')[i], w, 1.4+.04*i, .4); 
        if i < 6: tooth(t+.32, ('childgiggle', 'giggle8', 'giggle9', 'small', 'giggle8', 'giggle9')[i], w, 1.35, .38)
    fx(8.85, 'chime', .3, fi=.01, fo=.8); voices((8.95, 'excited', 0, 1.25, .46), (9.4, 'babylaugh', 1, 1.3, .44), (9.95, 'childgiggle', 2, 1.3, .38), (10.4, 'excited', 1, 1.4, .4), (10.75, 'babylaugh', 0, 1.35, .4))
    for i in range(9): popp(9.0+.25*i, .3, .9+.2*(i % 2)); click(9.125+.25*i, .3, 'ratchet3', 1.4)
    voices((11.3, 'wee', 0, [1.3, 1.0], .46), (11.85, 'giggle8', 1, 1.3, .4)); laughs(11.25, 9)
    ending(12.7); bed(2.55, 8.8, 5, 2)
