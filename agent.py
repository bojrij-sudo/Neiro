import json
import datetime
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer

BASE = Path(__file__).parent

def load_json(path: Path, default: dict) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default

def save_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

def think(cfg: dict, mem: dict, user_text: str) -> str:
    text = user_text.strip().lower()
    if text in cfg["actions"]:
        action = cfg["actions"][text]
        if action == "CMD_CLEAR_MEMORY":
            mem["facts"], mem["history"] = [], []
            save_json(BASE / cfg["memory_file"], mem)
            return "Память очищена."
        if action == "CMD_SHOW_MEMORY":
            if not mem["facts"]: return "Я пока ничего не запомнила."
            return "Вот что я помню:\n" + "\n".join(f"- {f}" for f in mem["facts"])
        if action == "CMD_TIME":
            return datetime.datetime.now().strftime("Сейчас %H:%M")
        return action
    
    if text.startswith("запомни:"):
        fact = user_text.split(":", 1)[1].strip()
        mem["facts"].append(fact)
        save_json(BASE / cfg["memory_file"], mem)
        return f'Запомнила: "{fact}".'

    mem["history"].append({"role": "user", "text": user_text})
    reply = f'Ты сказал: «{user_text}». Я простой бот.'
    mem["history"].append({"role": "bot", "text": reply})
    
    if len(mem["history"]) > cfg.get("max_history", 20):
        mem["history"] = mem["history"][-cfg.get("max_history", 20):]
    save_json(BASE / cfg["memory_file"], mem)
    return reply

class Handler(BaseHTTPRequestHandler):
    cfg = load_json(BASE / "config.json", {})
    mem = load_json(BASE / cfg.get("memory_file", "memory.json"), {"facts": [], "history": []})

    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            # Читаем файл index.html
            try:
                html_content = (BASE / "index.html").read_text(encoding="utf-8")
                self.wfile.write(html_content.encode('utf-8'))
            except FileNotFoundError:
                self.wfile.write(b"<h1>Файл index.html не найден!</h1>")
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length).decode('utf-8')
        
        # Получаем сообщение от фронтенда
        user_msg = post_data.split('=')[1] if '=' in post_data else post_data
        
        # Логика бота
        response_text = think(self.cfg, self.mem, user_msg)
        
        self.send_response(200)
        self.send_header('Content-type', 'text/plain; charset=utf-8')
        self.end_headers()
        self.wfile.write(response_text.encode('utf-8'))

if __name__ == "__main__":
    server_address = ('', 8000) # Порт 8000
    httpd = HTTPServer(server_address, Handler)
    print(f'Сервер запущен на http://localhost:8000')
    httpd.serve_forever()
