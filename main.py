'''
query type

PROD TO BROK
PUSH {"task_id":"123", "payload":"render_video"}

WORK TO BROK
PULL {"worker_id":"abc"}

WORK TO BROK
ACK {"worker_id":"abc", "task_id":"123", "status":"100"}

WORK TO BROK
HEARTBEAT {"task_id":"123", "worker_id":"abc"}


'''