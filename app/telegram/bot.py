import os
import json
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

STATE_PATH = Path(__file__).resolve().parent.parent.parent / "state" / "telegram_state.json"


def _load_state():
    if STATE_PATH.exists():
        return json.loads(STATE_PATH.read_text("utf-8"))
    return {"last_update_id": 0}


def _save_state(state):
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), "utf-8")


class TelegramBot:
    def __init__(self, cfg):
        self.cfg = cfg
        env_path = Path(__file__).resolve().parent.parent.parent / ".env"
        load_dotenv(env_path)
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.chat_id = os.getenv("TELEGRAM_CHAT_ID")
        if not self.token or not self.chat_id:
            raise RuntimeError("Missing TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID in .env")
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        self.state = _load_state()

    def notify(self, text: str):
        requests.post(f"{self.base_url}/sendMessage", json={"chat_id": self.chat_id, "text": text})

    def _get_updates(self):
        params = {"offset": self.state.get("last_update_id", 0) + 1, "timeout": 25}
        r = requests.get(f"{self.base_url}/getUpdates", params=params, timeout=30)
        r.raise_for_status()
        return r.json().get("result", [])

    def _parse_decision(self, text: str):
        t = text.strip().lower()
        if t.startswith("피드백") or t.startswith("수정"):
            feedback = text.split(":", 1)[-1].strip() if ":" in text else text
            return {"status": "feedback", "feedback": feedback}

        if any(x in t for x in ["ok", "ㅇㅋ", "승인", "업로드", "진행"]):
            # target 결정
            if "fb" in t or "페북" in t or "페이스북" in t:
                return {"status": "approve", "target": "facebook"}
            if "ig" in t or "인스타" in t:
                return {"status": "approve", "target": "instagram"}
            if "둘다" in t or "both" in t or "동시" in t:
                return {"status": "approve", "target": "both"}
            return {"status": "approve", "target": "both"}

        if "취소" in t or "중단" in t:
            return {"status": "cancel"}

        return None

    def request_approval(self, drafts):
        msg = (
            "[SNS 초안]\n\n"
            f"[FB]\n{drafts['facebook']}\n\n"
            f"[IG]\n{drafts['instagram']}\n\n"
            "응답 예시:\n"
            "- OK / 승인 / ㅇㅋ\n"
            "- fb 승인 / ig 승인 / 둘다 승인\n"
            "- 피드백: ~~~\n"
            "- 취소"
        )
        self.notify(msg)

        # 승인 루프 (최대 2시간 대기)
        start = time.time()
        while time.time() - start < 7200:
            updates = self._get_updates()
            for u in updates:
                self.state["last_update_id"] = max(self.state.get("last_update_id", 0), u["update_id"])
                _save_state(self.state)
                text = u.get("message", {}).get("text")
                if not text:
                    continue
                decision = self._parse_decision(text)
                if decision:
                    return decision
            time.sleep(2)

        return {"status": "timeout"}
