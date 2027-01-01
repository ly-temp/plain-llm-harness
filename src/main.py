import sys
from agent import load_messages, run_agent

def chat() -> None:
    for msg in load_messages()[-5:]:
        print(f"{msg['role']}: {msg['content']}", "\n")
    while True:
        line = input("> ").strip()
        if not line:
            continue
        run_agent(line)

def schedule() -> None:
    from datetime import datetime, timedelta, timezone
    run_agent(f"You are triggered, you have been scheduled to run hourly. Now is {datetime.now(timezone(timedelta(hours=+8))).isoformat(timespec="seconds")}. You should read chat history or memory to see if there are anything you want to do. And update memory after things done. Besides, you can try to send message to user via tool, if necessary. You can act freely, just like real human. The output message is not visible to user in schedule mode, unless you call send_message().", is_save=False)


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <chat|schedule>")

    command = sys.argv[1]
    if command == "chat":
        chat()
    elif command == "schedule":
        schedule()


if __name__ == "__main__":
    main()
