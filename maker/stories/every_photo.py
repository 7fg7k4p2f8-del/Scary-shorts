from pictures import *
STORY={'title': 'Every Photo',
 'hook': 'LOOK BEHIND ME',
 'voice': 'am_michael',
 'speed': 1.18,
 'L': [('p1', "There's a man in every photo I've ever taken.", 0.35, 'shutter'),
       ('p1', "I only noticed last night. He's always in the back. Always tiny.", 0.3, None),
       ('p2', 'My birthday, when I was six. There he is, by the trees.', 0.25, 'shutter'),
       ('p3', 'Graduation. Same man. Same hat. A little closer.', 0.25, 'shutter'),
       ('p4', "My wedding. He's standing right behind the last row.", 0.4, 'shutter'),
       ('p4', 'He never gets older. He just gets closer.', 0.5, None),
       ('p5', 'So this morning, I took a picture of my empty living room.', 0.3, 'shutter'),
       ('p5', "And he wasn't in it. I almost cried. He was finally gone.", 0.6, None),
       ('p6', 'Then I saw who was holding the camera, in the mirror.', 0.3, None),
       ('p7', "It wasn't me.", 0.6, 'hit')]}
PL=dict(p1=p1,p2=lambda:pol(s6,'My 6th birthday'),p3=lambda:pol(grad_,'Graduation'),p4=lambda:pol(wed,'Our wedding'),p5=lambda:pol(liv,'Today'),p6=p6,p7=p7)
