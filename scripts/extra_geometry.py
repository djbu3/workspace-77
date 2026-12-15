import native
from common import *
for i in dev():
    if report(i)['violations'] and not (W/'geometry'/(i+'.json')).exists():
        native.emit(i)
