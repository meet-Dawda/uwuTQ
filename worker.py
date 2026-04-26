import asyncio
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
import aiohttp
import random

async def heartBeat(url="http://localhost:8000/heartbeat", workerId:str="worker1", taskId:str="123"):
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, params={"workerId": workerId, "taskId": taskId}) as response:
                    if response.status == 200:
                        print("Heartbeat successful")
                    else:
                        print(f"Heartbeat failed with status code: {response.status}")
        except Exception as e:
            print(f"Error sending heartbeat: {e}")
        await asyncio.sleep(60) 



async def work(workerId:str="worker1", taskId:str="123"):
    print("working...")
    heartbeatTask= asyncio.create_task(heartBeat(workerId=workerId, taskId=taskId))
    await asyncio.sleep(1)
    heartbeatTask.cancel()
    print("done working")
    #ack the broker with async io at localhost:8000/ack
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post("http://localhost:8000/ack", params={"workerId": workerId, "taskId": taskId, "status": "done"}) as response:
                if response.status==200:
                    print("ACK SUCCESSFUL")
                else:
                    print(f"ACK FAILED WITH STATUS CODE: {response.status}")
    except Exception as e:
        print(f"Error sending ACK: {e}")





async def main(worker_id=f"worker-{random.randint(1000, 9999)}"):
    # worker_id = f"worker-{random.randint(1000, 9999)}"
    
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post("http://localhost:8000/consumerTakesTasks", params={"workerId": worker_id}) as response:
                    if response.status==200:
                        data=await response.json()
                        print(f"recieved data: {data}")
                        taskId = data["task_id"]
                        await work(worker_id, taskId)
                    else:
                        print(f"IG NO WORK FAILED WITH STATUS CODE: {response.status}")
                        await asyncio.sleep(5)

        except Exception as e:
            print(f"ERROR: {e}")
            await asyncio.sleep(5)


def startWorking(processId):
    asyncio.run(main())
if __name__ == "__main__":
    # asyncio.run(main()) 
    import uuid
    startWorking(uuid.uuid4().hex[:4])
    