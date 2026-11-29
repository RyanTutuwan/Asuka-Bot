
import os.path

from datetime import datetime, timezone, date
from zoneinfo import ZoneInfo
import database
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build


SCOPES = ["https://www.googleapis.com/auth/calendar.readonly"]


def get_calendar_service():
    credentials = None

    if os.path.exists("token.json"):
        credentials = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not credentials or not credentials.valid:
        if credentials and credentials.expired and credentials.refresh_token:
            credentials.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json",
                SCOPES
            )
            credentials = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(credentials.to_json())

    return build("calendar", "v3", credentials=credentials)


def get_upcoming_calendar_events():
    service = get_calendar_service()

    now = datetime.now(timezone.utc).isoformat()

    events_result = service.events().list(
        calendarId="c_0rf64db0imdhu58srfhs8t04ak@group.calendar.google.com",
        timeMin=now,
        maxResults=10,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    return events_result.get("items", [])


if __name__ == "__main__":
    events = get_upcoming_calendar_events()

    if not events:
        print("No upcoming events found.")
    else:
        for event in events:
            name = event.get("summary", "Untitled event")
            start = event.get("start", {})

            event_time = start.get("dateTime", start.get("date"))

            print(f"{name} - {event_time}")

def sync_calendar_events():
    service = get_calendar_service()

    now = datetime.now(timezone.utc).isoformat()

    events_result = service.events().list(
        calendarId="c_0rf64db0imdhu58srfhs8t04ak@group.calendar.google.com",
        timeMin=now,
        maxResults=2500,
        singleEvents=True,
        orderBy="startTime"
    ).execute()

    events = events_result.get("items", [])

    for event in events:
        name = event.get("summary", "Untitled event")
        description = event.get("description", "")
        event_id = event["id"]

        start = event["start"]

        if "dateTime" in start:
            event_date = datetime.fromisoformat(
                start["dateTime"].replace("Z", "+00:00")
            )

            if event_date.tzinfo is None:
                event_date = event_date.replace(
                    tzinfo=ZoneInfo("America/New_York")
                )

        else:
            event_date = datetime.combine(
                date.fromisoformat(start["date"]),
                datetime.min.time(),
                tzinfo=ZoneInfo("America/New_York")
            )

        event_date = event_date.astimezone(ZoneInfo("UTC"))
        event_date = event_date.strftime("%Y-%m-%d %H:%M:%S")

        database.add_google_event(
            name,
            description,
            event_date,
            event_id
        )

    print(f"Synced {len(events)} Google Calendar events.")