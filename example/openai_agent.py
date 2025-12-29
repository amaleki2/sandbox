import os
import json
from openai import OpenAI
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.sandbox import Sandbox
from src.session import SandboxSession
from src.config import SandboxConfig
from src.logger import PrintLogger


class OpenAITerminalAgent:
    def __init__(self, api_key: str, config_path: str = "sandbox.yaml", model: str = "gpt-4o-mini"):
        self.client = OpenAI(api_key=api_key)
        self.model = model
        self.conversation_history = []

        session = SandboxSession.create()
        config = SandboxConfig.from_yaml(config_path)
        logger = PrintLogger(session)
        self.sandbox = Sandbox(session, config, logger)

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "execute_terminal_command",
                    "description": "Execute a terminal command in a secure sandbox environment. The sandbox runs in Docker with security controls including command filtering, filesystem permissions, network access controls, and rate limiting.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "command": {
                                "type": "string",
                                "description": "The terminal command to execute (e.g., 'ls -la', 'cat file.txt', 'python script.py')"
                            }
                        },
                        "required": ["command"],
                        "additionalProperties": False
                    }
                }
            }
        ]

        self.system_prompt = """You are a helpful AI assistant with access to a secure terminal sandbox.

You can execute terminal commands using the execute_terminal_command function. The sandbox has the following security controls:
- Command allowlist/blocklist filtering
- Filesystem read/write permission controls
- Network domain access restrictions
- Rate limiting on commands, network requests, and file operations

When a user asks you to perform tasks that require terminal commands, use the terminal tool to execute them.
Always explain what you're doing and show the command output to the user.

If a command is blocked or fails, explain why and suggest alternatives if possible."""

    def execute_terminal_command(self, command: str) -> dict:
        result = self.sandbox.execute_command(command)

        return {
            "success": result.success,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "blocked": result.blocked,
            "blocked_reason": result.blocked_reason
        }

    def chat(self, user_message: str) -> str:
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        messages = [
            {"role": "system", "content": self.system_prompt}
        ] + self.conversation_history

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=self.tools,
            tool_choice="auto"
        )

        response_message = response.choices[0].message
        tool_calls = response_message.tool_calls

        if tool_calls:
            self.conversation_history.append(response_message)

            for tool_call in tool_calls:
                function_name = tool_call.function.name
                function_args = json.loads(tool_call.function.arguments)

                if function_name == "execute_terminal_command":
                    print(f"\n🔧 Executing: {function_args['command']}")
                    function_response = self.execute_terminal_command(
                        command=function_args["command"]
                    )

                    self.conversation_history.append({
                        "tool_call_id": tool_call.id,
                        "role": "tool",
                        "name": function_name,
                        "content": json.dumps(function_response)
                    })

            second_response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "system", "content": self.system_prompt}] + self.conversation_history
            )

            final_message = second_response.choices[0].message.content
            self.conversation_history.append({
                "role": "assistant",
                "content": final_message
            })

            return final_message
        else:
            assistant_message = response_message.content
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })
            return assistant_message


def main():
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("Error: OPENAI_API_KEY environment variable not set")
        sys.exit(1)

    config_path = os.getenv("SANDBOX_CONFIG_PATH", "sandbox.yaml")

    print("🤖 OpenAI Terminal Agent initialized")
    print("Type 'exit' or 'quit' to end the session\n")

    agent = OpenAITerminalAgent(api_key=api_key, config_path=config_path)

    while True:
        try:
            user_input = input("You: ").strip()

            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break

            if not user_input:
                continue

            response = agent.chat(user_input)
            print(f"\nAssistant: {response}\n")

        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}\n")


if __name__ == "__main__":
    main()
