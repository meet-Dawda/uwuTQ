import asyncio
import aiohttp
import time

async def shove_single_task(session, task_id):
    url = "http://localhost:8000/producerShovesTasks"
    payload = {
        "task_id": str(task_id), 
        "payload": f"render_video_frame_{task_id}"
    }
    
    try:
        async with session.post(url, json=payload) as response:
            if response.status == 200:
                print(f"[ SUCCESS ]Successfully shoved task {task_id}")
            else:
                print(f"[ ERROR ] Failed to shove task {task_id}. Status: {response.status}")
    except Exception as e:
        print(f"[ WARN ] Error on task {task_id}: {e}")

async def main():
    print("[ LOG ] Preparing to shove 50 tasks into UwUTQ...")
    start_time = time.time()
    
    async with aiohttp.ClientSession() as session:
        # Create a list of 50 concurrent futures
        tasks = [shove_single_task(session, i) for i in range(1, 51)]
        
        # Fire all 50 requests over the TCP socket simultaneously!
        await asyncio.gather(*tasks)
        
    end_time = time.time()
    print(f"[ LOG ] Finished sending 50 tasks in {end_time - start_time:.2f} seconds!")

if __name__ == "__main__":
    asyncio.run(main())