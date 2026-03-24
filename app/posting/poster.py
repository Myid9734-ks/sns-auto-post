import json
import time
import re
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)


def _shot(page, name):
    ts = int(time.time())
    path = LOG_DIR / f"{ts}_{name}.png"
    page.screenshot(path=str(path), full_page=True)
    return str(path)


BASE_DIR = Path(__file__).resolve().parent.parent.parent
CONFIG_PATH = BASE_DIR / "config.json"


def _load_config():
    return json.loads(CONFIG_PATH.read_text("utf-8"))


class Poster:
    def __init__(self, cfg):
        self.cfg = cfg
        self.selectors = cfg.get("selectors", {})

    def publish(self, drafts, images, target):
        results = {}
        max_images = self.cfg.get("posting", {}).get("maxImages", 10)
        images = images[:max_images]
        with sync_playwright() as p:
            # 기존 크롬 프로필 사용 (로그인 유지)
            user_data_dir = self.cfg.get("chromeUserDataDir")
            chrome_exe = self.cfg.get("chromeExecutable")
            context = p.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=False,
                executable_path=chrome_exe,
                args=["--start-maximized"]
            )
            page = context.new_page()

            if target in ("facebook", "both"):
                results["facebook"] = self._post_facebook(page, drafts["facebook"], images)

            if target in ("instagram", "both"):
                results["instagram"] = self._post_instagram(page, drafts["instagram"], images)

            # 테스트 확인용: 짧게 유지
            page.wait_for_timeout(20000)
        return results

    def _first_visible(self, page, selectors, timeout=10000):
        end = time.time() + (timeout / 1000)
        while time.time() < end:
            for selector in selectors:
                locator = page.locator(selector).first
                try:
                    if locator.count() > 0 and locator.is_visible():
                        return locator
                except Exception:
                    continue
            page.wait_for_timeout(250)
        raise PlaywrightTimeoutError(f"Visible selector not found: {selectors}")

    def _click_first_visible(self, page, selectors, timeout=10000, force=False):
        locator = self._first_visible(page, selectors, timeout=timeout)
        locator.scroll_into_view_if_needed()
        try:
            locator.click(force=force)
        except Exception:
            locator.click(force=True)
        return locator

    def _wait_for_instagram_stage(self, page, selectors, timeout=15000, visible=True):
        if visible:
            self._first_visible(page, selectors, timeout=timeout)
            page.wait_for_timeout(700)
            return

        end = time.time() + (timeout / 1000)
        while time.time() < end:
            for selector in selectors:
                if not selector:
                    continue
                locator = page.locator(selector).first
                try:
                    if locator.count() > 0:
                        page.wait_for_timeout(700)
                        return locator
                except Exception:
                    continue
            page.wait_for_timeout(250)
        raise PlaywrightTimeoutError(f"Stage selector not found: {selectors}")

    def _wait_for_instagram_post_upload_ready(self, page, timeout=20000):
        ready_selectors = [
            "button:has-text('다음')",
            "div[role='button']:has-text('다음')",
            "text=다음",
            "img[src^='blob:']",
            "div[role='dialog'] img",
        ]
        self._first_visible(page, ready_selectors, timeout=timeout)
        page.wait_for_timeout(1200)

    def _post_facebook(self, page, text, images):
        sel = self.selectors.get("facebook", {})
        page.goto("https://www.facebook.com", wait_until="domcontentloaded", timeout=90000)
        time.sleep(2)

        _shot(page, "fb_01_loaded")
        # 작성 박스 클릭 -> 게시물 만들기 창 오픈, 포커스 자동 부여 기대
        page.click(sel["composer"])
        time.sleep(1)
        _shot(page, "fb_02_composer_open")

        # 이미지 업로드 (추가 클릭 없이 직접 지정)
        file_input = page.locator(sel["file_input"]).first
        file_input.set_input_files([img["path"] for img in images])
        time.sleep(2)
        _shot(page, "fb_03_image_attached")

        # 텍스트 입력 (추가 클릭 없이 바로 타이핑)
        page.keyboard.type(text, delay=80)
        time.sleep(1)
        _shot(page, "fb_04_text_filled")

        # 다음 단계 클릭 후 실제 전환 확인
        try:
            next_btn = page.locator("span", has_text="다음").last
            next_btn.scroll_into_view_if_needed()
            next_btn.click(force=True)
        except Exception:
            try:
                page.get_by_text("다음", exact=True).last.click(force=True)
            except Exception:
                page.locator(sel["next_button"]).first.click(force=True)
        time.sleep(3)
        _shot(page, "fb_05_after_next")
        moved = page.evaluate(
            """() => {
                const bodyText = document.body.innerText || '';
                return bodyText.includes('게시물 설정') || bodyText.includes('게시 대상') || bodyText.includes('나만 보기') || bodyText.includes('게시');
            }"""
        )
        return "after_next" if moved else "next_click_failed"

    def _click_instagram_next(self, page, step_name, expect_selectors=None):
        next_selectors = [
            "button:has-text('다음')",
            "div[role='button']:has-text('다음')",
            "text=다음",
        ]
        self._click_first_visible(page, next_selectors, timeout=15000, force=True)
        if expect_selectors:
            self._wait_for_instagram_stage(page, expect_selectors, timeout=15000)
        else:
            page.wait_for_timeout(2000)
        _shot(page, step_name)

    def _fill_instagram_caption(self, page, text, configured_selector=None):
        selectors = []
        if configured_selector:
            selectors.append(configured_selector)
        selectors.extend([
            "div[role='dialog'] div[role='textbox'][contenteditable='true']",
            "div[role='textbox'][contenteditable='true'][aria-label*='문구']",
            "div[role='textbox'][contenteditable='true'][aria-label*='caption' i]",
            "textarea[aria-label*='문구']",
            "textarea[placeholder*='문구']",
            "div[contenteditable='true'][data-lexical-editor='true']",
        ])

        def read_content(locator):
            try:
                return locator.evaluate(
                    """el => {
                        const value = ('value' in el && typeof el.value === 'string') ? el.value : '';
                        const text = (el.innerText || el.textContent || '').replace(/\u200B/g, '').trim();
                        return value || text;
                    }"""
                ).strip()
            except Exception:
                return ""

        box = self._first_visible(page, selectors, timeout=15000)
        box.scroll_into_view_if_needed()
        box.click(force=True)
        page.wait_for_timeout(500)

        attempts = []

        # 1) contenteditable에는 실제 키보드 입력이 가장 안정적
        try:
            page.keyboard.press("Meta+A")
            page.keyboard.press("Backspace")
            page.keyboard.insert_text(text)
            page.wait_for_timeout(800)
            content = read_content(box)
            attempts.append(("keyboard_insert", content))
            if content:
                return box
        except Exception:
            pass

        # 2) Playwright fill fallback
        try:
            box.fill(text, timeout=5000)
            page.wait_for_timeout(800)
            content = read_content(box)
            attempts.append(("fill", content))
            if content:
                return box
        except Exception:
            pass

        # 3) 최후 수단: DOM에 주입하고 input 이벤트 발생
        try:
            box.evaluate(
                """(el, value) => {
                    el.focus();
                    if ('value' in el) {
                        el.value = value;
                    } else {
                        el.textContent = value;
                    }
                    el.dispatchEvent(new InputEvent('input', { bubbles: true, inputType: 'insertText', data: value }));
                    el.dispatchEvent(new Event('change', { bubbles: true }));
                }""",
                text,
            )
            page.wait_for_timeout(800)
            content = read_content(box)
            attempts.append(("dom_inject", content))
            if content:
                return box
        except Exception:
            pass

        raise RuntimeError(f"Instagram caption box located, but text did not stick: {attempts}")

    def _post_instagram(self, page, text, images):
        sel = self.selectors.get("instagram", {})
        page.goto("https://www.instagram.com", wait_until="domcontentloaded", timeout=90000)
        try:
            page.wait_for_load_state("networkidle", timeout=5000)
        except PlaywrightTimeoutError:
            pass
        page.wait_for_timeout(2000)

        _shot(page, "ig_01_loaded")
        # 새 게시물 버튼
        self._click_first_visible(page, [
            sel.get("create_button", ""),
            "svg[aria-label='새로운 게시물']",
            "a[href='/create/select/']",
            "div[role='button'] svg[aria-label='새로운 게시물']",
        ], timeout=15000)
        self._wait_for_instagram_stage(page, [
            sel.get("file_input", ""),
            "input[type='file']",
            "div[role='dialog']",
            "button:has-text('선택')",
            "div[role='button']:has-text('선택')",
        ], timeout=15000, visible=False)
        _shot(page, "ig_02_create_clicked")

        # 파일 업로드 (첫 번째 file input 사용)
        file_input = page.locator(sel["file_input"]).first
        file_input.set_input_files([img["path"] for img in images])
        self._wait_for_instagram_post_upload_ready(page, timeout=20000)
        _shot(page, "ig_03_image_attached")

        # 다음 → 캡션 입력까지 (공유 직전에서 중단)
        self._click_instagram_next(page, "ig_04_next1", expect_selectors=[
            "button:has-text('다음')",
            "div[role='button']:has-text('다음')",
            "text=다음",
            sel.get("caption_textarea", ""),
            "div[role='dialog'] div[role='textbox'][contenteditable='true']",
        ])
        self._click_instagram_next(page, "ig_05_next2", expect_selectors=[
            sel.get("caption_textarea", ""),
            "div[role='dialog'] div[role='textbox'][contenteditable='true']",
            "div[role='textbox'][contenteditable='true'][aria-label*='문구']",
            "div[role='textbox'][contenteditable='true'][aria-label*='caption' i]",
            "button:has-text('공유하기')",
            "div[role='button']:has-text('공유하기')",
        ])
        self._fill_instagram_caption(page, text, sel.get("caption_textarea"))
        _shot(page, "ig_06_caption_filled")

        share_button = self._first_visible(page, [
            sel.get("share_button", ""),
            "button:has-text('공유')",
            "button:has-text('공유하기')",
            "div[role='button']:has-text('공유')",
            "div[role='button']:has-text('공유하기')",
        ], timeout=15000)
        share_button.wait_for(state="visible", timeout=15000)
        if not share_button.is_enabled():
            page.wait_for_timeout(1500)
        if not share_button.is_visible():
            raise RuntimeError("Instagram share button was not visible after caption fill")
        _shot(page, "ig_07_ready_to_share")
        return "ready_to_share"
