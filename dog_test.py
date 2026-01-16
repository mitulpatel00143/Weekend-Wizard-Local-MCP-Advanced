import time
from server_fun import random_dog

for i in range(5):
    try:
        r = random_dog()
        print(i, r)
    except Exception as e:
        print(i, {'error': str(e)})
    time.sleep(1)
