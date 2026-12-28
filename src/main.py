import sys
from agent import load_messages, run_agent


def chat() -> None:
    for msg in load_messages()[-5:]:
        print(f"{msg['role']}: {msg['content']}")
    while True:
        line = input("> ").strip()
        if not line:
            continue
        print(run_agent(line))

def schedule() -> None:
    run_agent('You are scheduled to run. You should read memory to see if there are anything you want to do. Besides, you can try whatsever you want according to your personality.')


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