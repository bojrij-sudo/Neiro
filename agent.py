import json
import datetime
from pathlib import Path

BASE = Path(__file__).parent

def load_json(path: Path, default: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                    encoding="utf-8")

def think(cfg: dict, mem: dict, user_text: str) -> str:
    text = user_text.strip().lower()

    # 1. Захардкоженные действия из конфига
    if text in cfg["actions"]:
        action = cfg["actions"][text]
        if action == "CMD_CLEAR_MEMORY":
            mem["facts"], mem["history"] = [], []
            save_json(BASE / cfg["memory_file"], mem)
            return "Память очищена."
        if action == "CMD_SHOW_MEMORY":
            if not mem["facts"]:
                return "Я пока ничего не запомнила."
            return "Вот что я помню:\n" + "\n".join(f"- {f}" for f in mem["facts"])
        if action == "CMD_TIME":
            return datetime.datetime.now().strftime("Сейчас %H:%M")
        return action

    # 2. Запоминаем факты: "запомни: ..."
    if text.startswith("запомни:"):
        fact = user_text.split(":", 1)[1].strip()
        mem["facts"].append(fact)
        save_json(BASE / cfg["memory_file"], mem)
        return f'Запомнила: "{fact}".'

    # 3. Обычный ответ: заглушка + история диалога
    mem["history"].append({"role": "user", "text": user_text})
    reply = f'Ты сказал: «{user_text}». Я простой бот — подключи LLM, чтобы отвечать умнее.'
    mem["history"].append({"role": "bot", "text": reply})

    # Обрезаем историю до лимита
    if len(mem["history"]) > cfg["max_history"]:
        mem["history"] = mem["history"][-cfg["max_history"]:]
    save_json(BASE / cfg["memory_file"], mem)
    return reply

def main():
    cfg = load_json(BASE / "config.json", {})
    mem = load_json(BASE / cfg.get("memory_file", "memory.json"),
                    {"facts": [], "history": []})

    print(f'{cfg.get("name", "Бот")} на связи. Напиши "помощь" для списка команд.')
    while True:
        user_text = input("Вы: ").strip()
        if not user_text:
            continue
        if user_text.lower() in ("выход", "exit"):
            save_json(BASE / cfg["memory_file"], mem)
            print("Пока! Память сохранена.")
            break
        print(f'{cfg.get("name", "Бот")}: {think(cfg, mem, user_text)}')

if __name__ == "__main__":
    main()
