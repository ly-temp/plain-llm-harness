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


def main() -> None:
    if len(sys.argv) = 0:
        return
    case sys.argv[1]:
        "chat":
            chat()


if __name__ == "__main__":
    main()