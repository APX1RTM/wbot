from threading import Thread
from time import sleep
from time import time

def time_counter():
    counter = 0
    error = ''
    try:
        while True:
            sleep(1)
            print('b')
            counter+=1
    except Exception as e:
        error = e
        print('bot is crashed')
    finally:
        print('a')
        with open(f'crush_report_{round(time())}.txt', 'w') as fh:
            fh.write(error)

def debug_timer():
    Thread(target=time_counter, daemon=True).start()
