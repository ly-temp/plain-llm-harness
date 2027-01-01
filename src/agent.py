import re
from pathlib import Path
from json_repair import loads
from pocketflow import Node, Flow
from llm import inference
from tool import CUSTOMIZATION, TOOLS, TOOL_MAP

HISTORY_PATH = Path("data/chat.history")
PART_SPLIT = re.compile(r"^------$", re.MULTILINE)
SYSTEM_PROMPT = (
    "Tools:\n" + "\n".join(f"- {tool.name}: {tool.desc}" for tool in TOOLS) + "\n"
    'you can only output one action, in JSON only: {"call":"<name>","argument":{"x":1,"y":2}} or {"final":"<answer>"}\n'
)

class Logger:
    def __init__(self):
        self.log: list[tuple[dict[str, str], bool]] = []
    def append(self, msg: dict[str, str], is_save: bool = True) -> None:
        self.log.append((msg, is_save))
        print(msg)
    def export(self, save_only=True) -> list[dict[str, str]]:
        return [msg for msg, is_save in self.log if not save_only or is_save]
    def __str__(self) -> str:
        return "\n".join(str(msg) for msg in self.export())


def load_messages() -> list[dict]:
    messages = []
    content = HISTORY_PATH.read_text()
    if content == "":
        content = "system: no chat history"
    content = PART_SPLIT.split(content)

    for part in content:
        role, message_content = part.strip().split(":", 1)
        role = role.strip()
        message_content = message_content.strip()
        if role == "tool":
            role = "user"
            message_content = f"Tool result: {message_content}"
        messages.append({"role": role, "content": message_content})
    return messages


def customization_prompt() -> str:
    return "\n\n".join(
        f"{name}\n{content}" for name, content in CUSTOMIZATION.items()
    )

def save_messages(message: list[dict]) -> None:
    content = "\n------\n".join(f"{msg['role']}: {msg['content']}" for msg in message)
    HISTORY_PATH.write_text(content + "\n")


class Think(Node):
    def prep(self, state):
        return state["history_message"][-10:] + \
            [{"role": "system", "content": customization_prompt()+SYSTEM_PROMPT}] + \
            state["new_message"].export(save_only=False)

    def exec(self, messages):
        return inference(messages).strip()

    def post(self, state, _prep_res, reply):
        message = {"role": "assistant", "content": reply}
        payload = loads(reply)
        if isinstance(payload, dict):
            if "final" in payload:
                state["answer"] = str(payload["final"])
                state["new_message"].append(message)
                return "done"
            if "call" in payload:
                state["call"] = (payload["call"], payload.get("argument"))
                state["new_message"].append(message, is_save=False)
                return "act"
        state["answer"] = str(reply)
        state["new_message"].append(message)
        return "done"

class Act(Node):
    def prep(self, state):
        return state["call"]

    def exec(self, call):
        name, argument = call
        try:
            tool = TOOL_MAP[name]
            if argument is None:
                return (call, str(tool.fn()))
            if isinstance(argument, dict):
                return (call, str(tool.fn(**argument)))
            if isinstance(argument, list):
                return (call, str(tool.fn(*argument)))
            return (call, str(tool.fn(argument)))
        except Exception as e:
            return (call, str(e))

    def post(self, state, _prep_res, result):
        call, call_result = result
        name, argument = call

        state["new_message"].append({"role": "user","content": f"Tool result: {name}({argument})={call_result}",},is_save=False)
        state["steps"] += 1
        return "done" if state["steps"] >= state["max_steps"] else "think"


think, act, done = Think(), Act(), Node()
think - "act" >> act
think - "think" >> think
think - "done" >> done
act - "think" >> think
act - "done" >> done
flow = Flow(start=think)


def run_agent(task, max_steps=10, is_save=True):
    history_message = load_messages()
    logger = Logger()
    logger.append({"role": "user", "content": task}, is_save=is_save)
    state = {
        "history_message": history_message,
        "new_message": logger,
        "steps": 0,
        "max_steps": max_steps,
        "call": None,
        "answer": None,
    }
    flow.run(state)
    save_messages(
        state["history_message"] + state["new_message"].export()
    )
    return state["answer"]


if __name__ == "__main__":
    run_agent("What is 12345 + 22267? and output current time.")
