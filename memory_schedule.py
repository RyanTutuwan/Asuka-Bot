import random
import requests

from io import BytesIO
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from apscheduler.schedulers.background import BackgroundScheduler

import database


scheduler = BackgroundScheduler(
    timezone="America/New_York"
)


def schedule_next_memory(client):
    delay = random.randint(24 * 60 * 60, 2 * 24 * 60 * 60)

    next_time = datetime.now(
        ZoneInfo("America/New_York")
    ) + timedelta(seconds=delay)

    scheduler.add_job(
        send_next_memory,
        trigger="date",
        run_date=next_time,
        args=[client],
        id="archive_sender",
        replace_existing=True
    )


    print(f"Asuka's next memory is scheduled in {delay // 60} minutes.")


def send_next_memory(client):
    try:
        memory = database.get_archive()

        if memory is None:
            print("Asuka's archive is empty.")
            return

        archive_id, message_text, file_id, channel_id, user_id, created_at = memory

        if file_id:
            file_response = client.files_info(file=file_id)
            file_info = file_response["file"]

            download_response = requests.get(
                file_info["url_private"],
                headers={
                    "Authorization": f"Bearer {client.token}"
                },
                timeout=30
            )

            download_response.raise_for_status()

            upload_response = client.files_upload_v2(
                file=BytesIO(download_response.content),
                filename=file_info.get("name", "archived-file"),
                channel=channel_id,
                initial_comment=message_text or "Asuka resurfaced a memory."
            )

            if not upload_response.get("ok"):
                raise RuntimeError("Slack failed to upload the archived file.")

        else:
            message_response = client.chat_postMessage(
                channel=channel_id,
                text=message_text or "Asuka resurfaced a memory."
            )

            if not message_response.get("ok"):
                raise RuntimeError("Slack failed to send the archived message.")

        database.delete_archive(archive_id)

        print(f"Asuka resurfaced memory {archive_id}.")

    except Exception as error:
        print(f"Failed to send archived memory: {error}")

    finally:
        schedule_next_memory(client)


def start_memory_scheduler(client):
    if not scheduler.running:
        scheduler.start()

    schedule_next_memory(client)

def get_next_memory_time():
    job = scheduler.get_job("archive_sender")

    if job:
        return job.next_run_time

    return None