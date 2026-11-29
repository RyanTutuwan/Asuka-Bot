import os
import re
import threading
from dotenv import load_dotenv

from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler
import memory_schedule
import database
import internet_check

load_dotenv()

database.initialize_database()
database.delete_expired_events()




app = App(token = os.getenv('SLACK_BOT_TOKEN'))
import reacting
import messaging
reacting.register_reactions(app)
messaging.register_messaging(app)
memory_schedule.start_memory_scheduler(app.client)


monitor_thread = threading.Thread(target=internet_check.monitor,args=(app.client,),daemon=True)
monitor_thread.start()






SocketModeHandler(app, os.getenv('SLACK_SOCKET_TOKEN')).start()
