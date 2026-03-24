import os
import json
import sys
from pathlib import Path
from datetime import datetime

# ensure app/ is on path
sys.path.append(str(Path(__file__).resolve().parent))

from drive.google_drive import DriveClient
from telegram.bot import TelegramBot
from posting.drafter import DraftBuilder
from posting.poster import Poster

BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config.json"
STATE_DIR = BASE_DIR / "state"
STATE_DIR.mkdir(exist_ok=True)


def load_config():
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    cfg = load_config()
    drive = DriveClient(cfg)
    bot = TelegramBot(cfg)
    drafter = DraftBuilder(cfg)
    poster = Poster(cfg)

    # 1) Drive 신규 이미지 감지
    images = drive.fetch_new_images()
    if not images:
        bot.notify("[SNS] 새 이미지가 없습니다.")
        return

    # 2) 초안 생성 (FB/IG 분리)
    drafts = drafter.build_drafts(images)

    # 3) 승인 루프
    decision = bot.request_approval(drafts)
    while decision["status"] == "feedback":
        drafts = drafter.apply_feedback(drafts, decision["feedback"])
        decision = bot.request_approval(drafts)

    # 4) 업로드 결정
    if decision["status"] == "approve":
        post_target = decision["target"]  # fb/ig/both
        results = poster.publish(drafts, images, post_target)
        bot.notify(f"[SNS] 업로드 완료: {results}")
        # 5) 업로드 후 Drive 삭제
        drive.delete_images(images)
        bot.notify("[SNS] Drive 사진 삭제 완료")
    else:
        bot.notify("[SNS] 승인 취소")


if __name__ == "__main__":
    main()
