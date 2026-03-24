class DraftBuilder:
    def __init__(self, cfg):
        self.cfg = cfg

    def build_drafts(self, images):
        # TODO: 이미지 분석/텍스트 생성 로직 (현재는 기본 템플릿)
        fb = "오늘 KiwoomDB 공유 설정 만지다가 캡처 한 장.\nEveryone에 전체 권한 켜져 있는 거 보고 순간 멈칫… 보안은 늘 방심하면 안 되는 듯.\n작은 설정도 다시 한번 점검하는 습관, 중요하네요."
        ig = "공유 권한 체크하다가 깜짝 😅\nEveryone 전체 권한은 역시 다시 보게 된다.\n#보안점검 #권한관리 #윈도우설정"
        return {"facebook": fb, "instagram": ig}

    def apply_feedback(self, drafts, feedback):
        # TODO: 피드백 반영 로직 (현재는 문자열 덧붙이기)
        drafts["facebook"] += f"\n\n[피드백 반영] {feedback}"
        drafts["instagram"] += f"\n\n[피드백 반영] {feedback}"
        return drafts
