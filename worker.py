
# from fastapi import FastAPI, HTTPException  # type: ignore
# from fastapi.middleware.cors import CORSMiddleware # type: ignore
# from pydantic import BaseModel # type: ignore
import requests
import hashlib
import asyncio
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
import aiohttp


async def heartBeat(url="http://localhost:8000/heartbeat", workerId:str="worker1"):
    while True:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json={"workerId": workerId}) as response:
            if response.status_code == 200:
                print("Heartbeat successful")
            else:
                print(f"Heartbeat failed with status code: {response.status_code}")
        except Exception as e:
            print(f"Error sending heartbeat: {e}")
        await asyncio.sleep(60) 

heartbeatTask= asyncio.create_task(heartBeat())


async def work(workerId:str="worker1", taskId:str="123"):
    print("working...")
    await asyncio.sleep(10)
    heartbeatTask.cancel()
    print("done working")
    try:
        response = requests.post("http://localhost:8000/ack", json={"workerId": workerId, "taskId": "123", "status": "100"})
        if response.status_code == 200:
            print("ACK successful")
        else:
            print(f"ack failed with status code: {response.status_code}")
    except Exception as e:
        print(f"Error sending ack: {e}")


