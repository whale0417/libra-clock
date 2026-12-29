import mech as m
from pathlib import Path
m.root=Path('FW/Guide').resolve();m.root.mkdir(exist_ok=True)
m.pre=m.root/'review'
m.new()
m.feature('Pin 1 index',lambda:m.poly([(1.1,10.8),(21.1,10.8),(23.82,14.8),(21.1,18.8),(1.1,18.8)]),20.4,22.4)
m.feature('Window insert',lambda:m.poly([(4.22,12.6),(19.75,12.6),(21.23,14.8),(19.75,17.0),(4.22,17.0)]),8.4,20.4)
m.feature('SWD 5x1.4 pitch 2.54',lambda:[m.circle(.7,17-2.54*i,14.8) for i in range(5)],0,26,'cut')
m.finish('SWD_Guide','#e4ad64')
