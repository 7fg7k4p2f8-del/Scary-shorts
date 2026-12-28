from pictures import *
STORY={'title': 'The Baby Monitor',
 'hook': "DON'T GO UPSTAIRS",
 'voice': 'af_nicole',
 'speed': 1.12,
 'L': [('mon', 'My baby monitor just whispered my name.', 0.35, 'static'),
       ('mon', "I live alone with my daughter. She's six months old. She can't talk.", 0.3, None),
       ('mon', 'I turned up the volume. I heard her breathing.', 0.3, None),
       ('mon2', 'And then, I heard someone singing to her.', 0.45, None),
       ('stairs', 'I ran for the stairs. And my phone lit up.', 0.2, 'buzz'),
       ('phone', 'It was a text from my mother.', 0.3, None),
       ('phone', 'I picked up the baby an hour ago. You looked so tired.', 0.6, None),
       ('stairs', 'I stopped halfway up. The house was empty.', 0.4, None),
       ('mon3', 'And from the monitor, a tiny voice said:', 0.3, None),
       ('mon3', 'She stopped walking. She knows.', 0.5, 'hit')],
 'glitch': ('mon', 'mon2', 'mon3')}
PL=dict(mon=lambda:mon(1),mon2=lambda:mon(2),mon3=lambda:mon(3),stairs=stairs,phone=phone)
