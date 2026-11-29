import re

def register_reactions(app):

    @app.message(r"<@U0ABPRAG8TV>")
    def joy_react(message,client):
        client.reactions_add(
            channel=message["channel"],
            name="joy_cat",
            timestamp=message["ts"]
        )
    @app.message(re.compile(r'react', re.IGNORECASE))
    def react_with(message,client):
        print("I'm reacting to a message!, message: ", message)
        reactions = []
        for word in message["text"].split():
            if word.startswith(":") and word.endswith(":"):
                reactions.append(word[1:-1])

        for reaction in reactions:
            client.reactions_add(
                channel=message["channel"],
                name=reaction,
                timestamp=message["ts"]
            )

    @app.event("reaction_added")
    def cleanup_reactions(event,client):
        item = event["item"]

        if item["type"] != "message":
            return

        response = client.reactions_get(channel=item["channel"], timestamp=item["ts"])
        reactions = response["message"].get("reactions", [])
        for reaction in reactions:
            if reaction["name"] == event["reaction"] and reaction["count"] > 1 and "U0ABPRAG8TV" in reaction.get("users", []):
                client.reactions_remove(
                    channel=item["channel"],
                    name=event["reaction"],
                    timestamp=item["ts"]
                )

    @app.event("reaction_added")
    def ten_or_more(event,client):
        item = event["item"]

        if item["type"] != "message":
            return

        response = client.reactions_get(channel=item["channel"], timestamp=item["ts"])
        reactions = response["message"].get("reactions", [])
        most_reacted = []
        for reaction in reactions:
            if "U0ABPRAG8TV" in reaction.get("users", []):
                continue
            elif reaction["name"] == event["reaction"] and reaction["count"] >= 10 :
                most_reacted.append(reaction)
        for reaction in most_reacted:
            client.reactions_add(
                            channel=item["channel"],
                            name=reaction["name"],
                            timestamp=item["ts"]
                        )
