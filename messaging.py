from importlib.metadata import files
import logging
import re
import sqlite3
from bs4 import BeautifulSoup
import requests
from io import BytesIO
from slack_bolt import app
import database
import calendar_sync
import greetings
import memory_schedule
import requests
from google.auth.exceptions import GoogleAuthError
from googleapiclient.errors import HttpError
from httplib2.error import HttpLib2Error
from slack_sdk.errors import SlackApiError, SlackRequestError

logger = logging.getLogger(__name__)


def register_messaging(app):
    @app.message(re.compile(r'@bande', re.IGNORECASE))
    def ask_bande(message, say):
        reply(message, say, text=f'Did you mean <@U06FGKN5MNJ>? If so I would also like a ride. Unit-02 is getting repaired rn. Banged it up killing this sick ass angel')

    @app.message(re.compile(r'auska', re.IGNORECASE))
    def wrong_name(message, say):
        say(text="you spelled it wrong",thread_ts=message["ts"])

    @app.message(re.compile(r'germany', re.IGNORECASE))
    def germany(message, say):
        reply(message, say, text=f'Kommt ihr auch aus Deutschland?')

    @app.message(re.compile(r'snizz', re.IGNORECASE))
    def snizz(message, say):
        reply(message, say, text=f'what is snizz')

    @app.event("app_mention")
    def bot_call(event, say):
        reply(event, say, text=f'hello im asuka langley soryu and I eva unit 02 and I am a very good pilot and I am very good at fighting angels. I think I do stuff around here')

    

    #HOLIDAYUPDATE

    @app.message(re.compile(r"christmas", re.IGNORECASE))
    def christmas(message, say):
        reply(message, say, text=f'Merry Christmas!')
    
    @app.message(re.compile(r"^nice\s+(.+)$", re.IGNORECASE))
    def add_nice_list(message, say):
        text = message.get("text", "")
        if message["user"] != "U0ABPRAG8TV":
            return
        match = re.match(r"^nice\s+(.+)$", text, re.IGNORECASE)
        if not match or not match.group(1).strip():
            reply(message, say, text="Please provide a name after `nice`.")
            return
        name = match.group(1).strip()
        database.add_santa(name, 1)
        reply(message, say, text=f'Added them')

    @app.message(re.compile(r"^naughty\s+(.+)$", re.IGNORECASE))
    def add_naughty_list(message, say):
        text = message.get("text", "")
        if message["user"] != "U0ABPRAG8TV":
            reply(message, say, text="hi")
            return
        match = re.match(r"^naughty\s+(.+)$", text, re.IGNORECASE)
        if not match or not match.group(1).strip():
            reply(message, say, text="Please provide a name after `naughty`.")
            return
        name = match.group(1).strip()
        database.add_santa(name, 0)
        reply(message, say, text=f'Added them')


    @app.message(re.compile(r"get nice list", re.IGNORECASE))
    def get_nice_list(message, say):
        if message["user"] != "U0ABPRAG8TV":
            reply(message, say, text="hi")
            return
        nice_list = database.get_nice_list()
        if not nice_list:
            reply(message, say, text=f'No one is on the nice list')
            return
        response_text = [name for _, name, _ in nice_list]
        reply(message, say, text=f'Nice list: {", ".join(response_text)}')

    @app.message(re.compile(r"get naughty list", re.IGNORECASE))
    def get_naughty_list(message, say):
        if message["user"] != "U0ABPRAG8TV":
            reply(message, say, text="hi")
            return
        naughty_list = database.get_naughty_list()
        if not naughty_list:
            reply(message, say, text=f'No one is on the naughty list')
            return
        response_text = [name for _, name, _ in naughty_list]
        reply(message, say, text=f'Naughty list: {", ".join(response_text)}')

    @app.message(re.compile(r"^r?switch\b", re.IGNORECASE))
    def switch_list(message, say):
        if message.get("user") != "U0ABPRAG8TV":
            return
        name = re.sub(
            r"^r?switch\b",
            "",
            message.get("text", ""),
            flags=re.IGNORECASE,
        ).strip()
        if not name:
            reply(message, say, text="Please provide a name to switch.")
            return
        if database.update_santa_status_by_name(name):
            reply(message, say, text=f'I switched {name}')
        else:
            reply(
                message,
                say,
                text=f"I couldn't switch {name}; the name must match exactly one entry.",
            )

    #HOLIDAYUPDATE





















    @app.message(re.compile(r"ryan", re.IGNORECASE))
    def name_handler(message, say):
        if message.get("subtype") == "slackbot_response":
            return

        if message.get("bot_id"):
            return

        reply(message, say, text=":joycat:")
            
    @app.message(re.compile(r'^!feature\b', re.IGNORECASE))
    def text_feature_request(message, say):
        request = re.sub(r'^!feature\b', '', message["text"], flags=re.IGNORECASE).strip()
        if not request:
            reply(message, say, text=f'Please tell me the feature you want!')
            return
        
        database.add_feature_request(request, message["user"], message["channel"])

        reply(message, say, text=f'Feature request saved! Thanks for the idea.')



    def check_internet():
        try:
            response = requests.get("http://vending.psiugt.com/",timeout = 10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text,"html.parser")
            text = soup.get_text(separator= " ", strip=True)


            if "error" in text.lower():
                return True
        except requests.RequestException as e:
            print("error checking site")
        return False
    @app.message(re.compile(r'wifi|wi-fi|internet|connection|network|eduroam', re.IGNORECASE))
    def is_internet_down(message, say):
        text = message.get("text", "")
        if "asuka" in text.lower() or ("down" in text.lower() or "running" in text.lower() or "broken" in text.lower() or "is there" in text.lower() or "wi-fi" in text.lower() or "eduroam" in text.lower()):
            status = check_internet()
            if status:
               say(text=f'yes the internet is down',thread_ts=message["ts"])
            else:
                say(text=f'no its running. dont bother me', thread_ts=message["ts"])
            


    @app.message(re.compile(r"^!whoredom\b", re.IGNORECASE))
    def archive(message, say):
        message_text = re.sub(r"^!whoredom\b","",message.get("text", ""),flags=re.IGNORECASE ).strip()
        user_id = message["user"]
        channel_id = message["channel"]
        created_at = message.get("ts", None)
        files = message.get("files", [])
        file_id = files[0]["id"] if files else None
        
        if not message_text and not files:
            reply(message, say, "dude what do you want")
            return
        database.add_archive(message_text, file_id, channel_id, user_id, created_at)

        if len(files) > 1 :
            reply(message,say, "I only stored the first file you sent")
        elif file_id:
            reply(message,say,"I got your file")
        else:
            reply(message,say,"i got it")

    @app.message(re.compile(r"^!filelarp\b", re.IGNORECASE))
    def file_larp(message, say):
        message_text = re.sub(r"^!filelarp\b","",message.get("text", ""),flags=re.IGNORECASE ).strip()
        files = message.get("files", [])
        file_id = files[0]["id"] if files else None

        if not files or not file_id:
            reply(message, say, "dude what do you want")
            return
        database.add_filelarp(file_id)

        if len(files) > 1 :
            reply(message,say, "I only stored the first file you sent")
        else:
            reply(message,say,"I got your file")
            
    @app.command("/nextmemory")
    def time_until_next_memory(ack, body, respond):
        ack()

        next_memory_time = memory_schedule.get_next_memory_time()

        if next_memory_time:
            respond(
                f"Asuka's next memory is scheduled for "
                f"{next_memory_time.strftime('%Y-%m-%d %H:%M:%S %Z')}."
            )
        else:
            respond("No memory is currently scheduled.")

    @app.command("/whoredom")
    def whoredom(ack,body,client,respond):
        ack()
        memory = database.get_archive()
        if body["user_id"] != "U0ABPRAG8TV":
            respond("dude what do you want")
            return 
        elif not memory:
            respond("archive is empty right now")
            return

        archive_id = memory[0]
        message_text = memory[1] or ""
        file_id = memory[2]
        channel_id = body["channel_id"]

        try:
            if file_id:
                file_info = client.files_info(file=file_id)["file"]

                file_url = file_info.get("url_private_download") or file_info["url_private"]

                response = requests.get(
                    file_url,
                    headers={"Authorization": f"Bearer {client.token}"}
                )
                response.raise_for_status()

                client.files_upload_v2(
                    file=BytesIO(response.content),
                    filename=file_info["name"],
                    channel=channel_id,
                    initial_comment=message_text or "_Asuka resurfaced a memory_"
                )

            else:
                client.chat_postMessage(
                    channel=channel_id,
                    text=message_text
                )

        except Exception as e:
            respond(f"Couldn't send that memory: {e}")
            return

        respond("memory resurfaced")


    @app.command("/asuka")
    def larp(ack,body,client,respond):
        ack()
        if  body["user_id"] != "U0ABPRAG8TV":
            respond("dude what do you want")
            return

        text = body["text"].strip()
        file_id = database.get_filelarp()
        if file_id:
            try:
                file_info = client.files_info(file=file_id)["file"]
                file_url = file_info.get("url_private_download") or file_info["url_private"]
                response = requests.get(
                    file_url,
                    headers={"Authorization": f"Bearer {client.token}"},
                    timeout=30,
                )
                response.raise_for_status()

                client.files_upload_v2(
                    file=BytesIO(response.content),
                    filename=file_info.get("name", "asuka-file"),
                    channel=body["channel_id"],
                    initial_comment=text,
                )
            except (requests.RequestException, SlackApiError, SlackRequestError) as error:
                respond(f"Couldn't send that file: {error}")
                return
        else:
            if not text:
                respond("dude what do you want")
                return
            client.chat_postMessage(channel=body["channel_id"], text=text)
    



    @app.command('/feature')
    def feature_request(ack, body, respond):
        ack()
        request = body["text"].strip()
        if not request:
            command_reply(body, respond, "tell me the feature you want!")
            return
        
        database.add_feature_request(request, body["user_id"], body["channel_id"])

        command_reply(body, respond, "Feature request saved! Thanks for the idea.")

    @app.command('/addevent')
    def add_event(ack, body, respond):
        ack()
    
        request = body["text"].strip()
        if not request:
            command_reply(body, respond, "Please provide event details in the format: `name | description | date`")
            return
        details = request.split('|')
        if len(details) != 3:
            command_reply(body, respond, "Please provide event details in the format: `name | description | date`")
            return
        event_date = database.convert_to_utc(details[2].strip())
        if not event_date:
            command_reply(body, respond, "I couldnt understand the date. Try something like `tomorrow at 7 PM`.")
            return
        database.add_event(details[0].strip(), details[1].strip(), event_date, body["user_id"], body["channel_id"])
        command_reply(body, respond, "event added!")

    @app.command('/upcomingevents')
    def upcoming_events(ack, body, respond):
        ack()
        database.delete_expired_events()
        sync_failed = False
        try:
            calendar_sync.sync_calendar_events()
        except (GoogleAuthError, HttpError, HttpLib2Error, OSError, sqlite3.Error):
            logger.exception("Failed to sync Google Calendar for /upcomingevents")
            sync_failed = True

        events = database.get_upcoming_events()
        if not events:
            if sync_failed:
                command_reply(
                    body,
                    respond,
                    "I couldn't refresh Google Calendar, and no saved upcoming events are available.",
                )
            else:
                command_reply(body, respond, "no upcoming events found")
            return
        response_text = (
            "Google Calendar couldn't refresh; showing saved events:\n"
            if sync_failed
            else "Upcoming Events:\n"
        )
        for event in events:
            response_text += f"- ID: {event[0]} | *{event[1]}* on {database.format_event_date(event[3])}: {event[2]}\n"
        command_reply(body, respond, response_text)

    @app.command('/change_event_time')
    def change_event_time(ack, body, respond):
        ack()
        request = body["text"].strip()
        if not request:
            command_reply(body, respond, "Please provide event details in the format: `event_id | new_date`")
            return
        details = request.split('|')
        if len(details) != 2:
            command_reply(body, respond, "Please provide event details in the format: `event_id | new_date`")
            return
        event_id = details[0].strip()
        new_date = details[1].strip()
        if not event_id.isdigit():
            command_reply(body, respond, "Please provide a valid event ID.")
            return
        new_event_date = database.convert_to_utc(new_date)
        if not new_event_date:
            command_reply(body, respond, "I couldnt understand the date. Try something like `tomorrow at 7 PM`.")
            return
        updated = database.update_event_time(int(event_id), new_event_date, body["user_id"])
        if updated: 
            command_reply(body, respond, "updated")
        else:
            command_reply(body, respond, "you dont have anything to hide")

    @app.command('/deleteevent')
    def delete_event(ack, body, respond):
        ack()
        event_id = body["text"].strip()
        if not event_id.isdigit():
            command_reply(body, respond, "Please provide an event ID.")
            return

        deleted = database.delete_event(int(event_id), body["user_id"])
        if deleted:
            command_reply(body, respond, "event deleted")
        else:
            command_reply(body, respond, "you dont have anything to hide")

    
    @app.message(re.compile(r"^(?!\s*!).*", re.IGNORECASE))
    def greet_asuka(message, say):
        text = message.get("text", "")

        response = greetings.detect_greeting(text)

        if response:
            if message["user"] == "U0ABPRAG8TV":
                response = "Hey rei"
            elif message["user"] == "U06FP5T3EDR":
                response = "Hey fartcon"

            reply(message, say, response)
            



    def reply(message, say, text):
        if message.get("thread_ts"):
            say(text=text, thread_ts=message["thread_ts"])
        else:
            say(text=text)
    def command_reply(body, respond, text):
        if body.get("thread_ts"):
            respond(text=text, thread_ts=body["thread_ts"])
        else:
            respond(text=text)