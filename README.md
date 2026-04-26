# UwUTQ
\>new entry in the UwU-suite  
\>fault-tolerant \
\>horizontally scalable \
\>multiprocessing-enabled  
\>distributed message broker\
\>built from scratch in pure Python. 

### I was today years old when i knew that
\>GIL is ahh  
\>can spawn multiple processes  
\>how actual message brokers work 
\>concurrency in action  
\>concept of heartbeat and unack queue

### Notes on spinning this dogshit
1. Install required packages
```
pip install -r requirements.txt
```
2. Run the broker that can be used as central queue
```
uvicorn broker:app --reload
```
3. Run the producer to shove 50 tasks up the processes ahh
```
python producer.py
```
4. Run the supervisor which itself gets all the cores and spawns processes (yeah i did it in a caveman way first lol)
```
python supervisor.py
```

Alternatively  
You can head up to the last commit 9db598890fc378efefc17516ab6c05d43cbaad97
and spin multiple instances of 
```
python worker.py
```


##### BASED ON POLLING LOL (bengall election uwu)
