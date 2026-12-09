# 콤보 실험실

가짜 시계로 게임을 한 프레임씩 돌리며 입력을 정확한 프레임에 넣는 Playwright 스크립트.

    python3 mkgame.py        # index.html → game.html (피해 기록 붙임)
    node ex.js               # 모든 실험 실행: 프레임별 피해·처치 시점 출력
    node ex.js slamThenCombo # 실험 하나만
    node show.js             # 콤보 시연 프레임을 fr/ 에 저장 (영상 만들기용)
    node cd2.js              # 던지기 쿨타임 후보별 초당 피해(허수아비)
