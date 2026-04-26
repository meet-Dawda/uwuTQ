


from fastapi import FastAPI, HTTPException  # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
from pydantic import BaseModel # type: ignore
import hashlib
import asyncio
from datetime import datetime, timedelta
from contextlib import asynccontextmanager


pendingQueue=[]
#dict(workerid:"", taskid:"", expiresAt:"")
#an asyncio thread that checks currTime > expiresAt, fuck the task off from this inFlight to PendingQueue(front) 
inFlightQueue=[]
#deadweights when back online must ping the server atleast q times before they be assigned any job
# (workerId, timesPinged)
deadWeights=[]
minPings=3

async def kill_em():
    while True:
        now = datetime.now()
        dead_tasks = []
        for item in inFlightQueue:
            if item["expiresAt"] < now:
                dead_tasks.append(item)
        for dead in dead_tasks:
            inFlightQueue.remove(dead)
            pendingQueue.insert(0, dead["task"])
            print(f"[REAPER] Task {dead['task'].get('task_id')} timed out. Requeued.")
            deadWeights.append((dead["workerId"], 0)) # need to have a chat with this one

        await asyncio.sleep(1)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Create the background task
    reaper_task = asyncio.create_task(kill_em())
    yield
    # Shutdown: Kill the task
    reaper_task.cancel()

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/producerShovesTasks")
async def shove_task(task:dict):
    #input is json
    #need to turn into dict
    '''
    PROD TO BROK
    PUSH {"task_id":"123", "payload":"render_video"}
    '''
    pendingQueue.append(task)
    return {"status": "Task queued", "queue_size": len(pendingQueue)}

@app.post("/consumerTakesTasks")
async def getTask(workerId: str):
    '''    
    WORK TO BROK
    PULL {"worker_id":"abc"}
    '''
    if workerId in [dw[0] for dw in deadWeights]:
        raise HTTPException(status_code=403, detail="You're currently marked as a dead weight. Please ping the server to regain your status.")
    if pendingQueue:
        task=pendingQueue.pop()
        inFlightQueue.append({
            "task": task,
            "workerId": workerId,
            "expiresAt": datetime.now() + timedelta(minutes=5)
        })
        return task
    raise HTTPException(status_code=404, detail="No tasks available")

@app.post("/heartbeat")
async def listenToYourHeart(workerId: str):
    '''
    WORK TO BROK
    HEARTBEAT {"task_id":"123", "worker_id":"abc"}
    '''
    for task in inFlightQueue:
        if task["workerId"] == workerId:
            task["expiresAt"] = datetime.now() + timedelta(minutes=5)
            return {"message": "oh hey sweetheart!"}
    
    raise HTTPException(status_code=404, detail="No tasks in flight for this worker")


@app.post("/ack")
async def ack(workerId: str, taskId: str, status: str):
    '''
    WORK TO BROK
    ACK {"worker_id":"abc", "task_id":"123", "status":"100"}
    '''
    for task in inFlightQueue:
        if task["workerId"] == workerId and task["task"]["task_id"] == taskId:
            inFlightQueue.remove(task)
            return {"message": "ack received, task removed from in-flight queue"}
    
    raise HTTPException(status_code=404, detail="No matching task in flight for this worker")

@app.post("/pingForYourLife")
async def pingForYourLife(workerId: str):
    '''
    WORK TO BROK
    PING {"worker_id":"abc"}
    '''
    for i, (deadWorkerId, pings) in enumerate(deadWeights):
        if deadWorkerId == workerId:
            pings += 1
            if pings >= minPings:
                deadWeights.pop(i)
                return {"message": "Welcome back! You're no longer a dead weight."}
            else:
                deadWeights[i] = (deadWorkerId, pings)
                return {"message": f"Ping received. {minPings - pings} more to go before you're back in action."}
    
    raise HTTPException(status_code=404, detail="Worker not found in dead weights")
