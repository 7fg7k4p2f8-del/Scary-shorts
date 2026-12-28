from pictures import *
STORY={'title': 'Floor Minus Four',
 'hook': 'THERE IS NO FLOOR -4',
 'voice': 'bm_george',
 'speed': 1.14,
 'L': [('l1', 'If the elevator stops at minus four, do not get out.', 0.35, 'ding'),
       ('l1', 'That was the only rule at my new night job. I laughed. The building has no basement.', 0.3, None),
       ('l2', 'At two a.m., I pressed the button for the lobby.', 0.25, 'ding'),
       ('n3|n2|n1|n0', 'Three. Two. One. Zero.', 0.3, None),
       ('n-1|n-2|n-3', 'Minus one. Minus two. It kept going down.', 0.35, None),
       ('l5', 'At minus four, the doors opened. And there was the lobby. The front desk. The street outside.', 0.35, 'ding'),
       ('l5', 'It looked perfect. The guard smiled, and waved me over.', 0.4, None),
       ('l5', 'I had one foot out the door, when my radio crackled.', 0.2, 'static'),
       ('l6', "It was the guard. He said: I'm in the lobby. Where are you?", 0.55, None),
       ('l7', 'And the man at the desk stopped smiling.', 0.5, 'hit')],
 'caption_y': {'l2': 1480}}
PL=dict(l1=lambda:lift('-4'),l2=l2,l5=lambda:lift('-4',1),l6=l6,l7=l7)
for q in('3','2','1','0','-1','-2','-3'): PL['n'+q]=lambda q=q:lift(q)
