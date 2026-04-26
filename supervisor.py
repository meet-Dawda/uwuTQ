import multiprocessing
import os
import time
from worker import startWorking

def bootstart():
    cores=multiprocessing.cpu_count()
    print(f"booting up with {cores} cores")
    spawners=max(1, cores-1)
    print(f"spawning {spawners} workers")


    processez=[]
    for i in range(spawners):
        p = multiprocessing.Process(target=startWorking, args=(f"P{i+1}",))
        processez.append(p)
        p.start()
        time.sleep(1)
    try:
        for p in processez:
            p.join()
    except KeyboardInterrupt:
        print("Shutting down workers...")
        for p in processez:
            p.terminate()
            p.join()
        print("All workers shut down.")
if __name__ == "__main__":
    bootstart()

