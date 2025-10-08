import os
from openai import OpenAI
#from google.colab import userdata
import json

# === API kæ˙Ë ===
openai_api_key = os.getenv("OPENAI_API_KEY")

if openai_api_key:
    client = OpenAI(api_key=openai_api_key)

    # === Tool funkcie ===
    def scitanie(a: int, b: int) -> int:
        return a + b

    def odcitanie(a: int, b: int) -> int:
        return a - b

    def nasobenie(a: int, b: int) -> int:
        return a * b

    def delenie(a: int, b: int) -> float:
        return a / b

    def faktorial(a: int) -> int:
        val = 1

        for i in range(1, a+1):
          val = val * i
        return val

    # === Tool definÌcie ===
    tools = [
        {
            "type": "function",
            "function": {
                "name": "scitanie",
                "description": "SËÌta dve ËÌsla",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer", "description": "PrvÈ ËÌslo"},
                        "b": {"type": "integer", "description": "DruhÈ ËÌslo"},
                    },
                    "required": ["a", "b"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "odcitanie",
                "description": "OdËÌta druhÈ ËÌslo od prvÈho",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer", "description": "PrvÈ ËÌslo"},
                        "b": {"type": "integer", "description": "DruhÈ ËÌslo"},
                    },
                    "required": ["a", "b"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "nasobenie",
                "description": "Vyn·sobÌ dve ËÌsla",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer", "description": "PrvÈ ËÌslo"},
                        "b": {"type": "integer", "description": "DruhÈ ËÌslo"},
                    },
                    "required": ["a", "b"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "delenie",
                "description": "VydelÌ prvÈ ËÌslo druh˝m",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer", "description": "PrvÈ ËÌslo"},
                        "b": {"type": "integer", "description": "DruhÈ ËÌslo"},
                    },
                    "required": ["a", "b"],
                },
            },
        },
    {
            "type": "function",
            "function": {
                "name": "faktorial",
                "description": "VypoËÌta faktori·l zo zadanÈho ËÌsla",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer", "description": "PrvÈ ËÌslo"},
                    },
                    "required": ["a"],
                },
            },
        },
      ]

    # === UûÌvateæ zad· prÌkaz len ako text ===
    prompt = input("Zadajte prÌkaz (napr. 'sËÌtaj 5 a 7', alebo faktori·l z 10): ")

    # === Poöleme poûiadavku do LLM ===
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        tools=tools,
        tool_choice="auto"       # LLM s·m vyberie spr·vny tool a vyparsuje ËÌsla
    )

    msg = response.choices[0].message

    # === Kontrola tool_calls ===
    print("\n=== KONTROLA TOOL CALLS ===")
    if hasattr(msg, "tool_calls") and msg.tool_calls:
        print("LLM zavolal tooly:")
        for tc in msg.tool_calls:
            print(f"- Tool: {tc.function.name}")
            print(f"  Args: {tc.function.arguments}")

            # Spracovanie volania toolu
            args = json.loads(tc.function.arguments)

            if tc.function.name == "scitanie":
                result = scitanie(**args)
            elif tc.function.name == "odcitanie":
                result = odcitanie(**args)
            elif tc.function.name == "nasobenie":
                result = nasobenie(**args)
            elif tc.function.name == "delenie":
                result = delenie(**args)
            elif tc.function.name == "faktorial":
                result = faktorial(**args)

            else:
                result = "Nezn·ma oper·cia"

            # Odoöleme v˝sledok sp‰ù do LLM, aby ho pekne sformuloval
            follow_up = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "user", "content": prompt},
                    msg,
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": str(result),
                    },
                ]
            )

            print("=== V›SLEDOK ===")
            print(follow_up.choices[0].message.content)

    else:
        print("LLM nezavolal ûiadny tool. Priama odpoveÔ modelu:")
        print(msg.content)



