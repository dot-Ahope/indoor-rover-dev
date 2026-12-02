# 2026-12-02 도구 사용 기록

- (§3.2, §4 에서 대체) 대문 GIF → ffmpeg(palettegen · 5 fps · 48 색) → 7.6 · 7.7 MB ✔ → 사용자 '프레임 · 시각화 구림' ✘
- (§4) 장면 영상 → `Docs/tools/fig_scene.py --style clean`(+ `lib_scene_clean.py`) → f2sa3 810 · f2rp4 1160 프레임 ✔ — 첫 판 글자 1.0 배는 README 폭에서 안 읽힘 → 1.45 배 ✔, 차체 흰 채움(사용자) ✔
- (§4) 촬영 + 장면 합성 → ffmpeg crop · drawtext · hstack → `Docs/media/2026-12-02_{box_return,west_corridor}.mp4` 30 fps ✔
- (§5) 학술지 톤 시안 → `fig_scene.py --style paper --still …` → `figures/style_cmp_*.png` ✔(채택은 clean)
- (§6) clean 배색 세 계열 → `fig_scene.py --style clean --still …` 전후 비교 → `figures/palette_cmp_families.png` ✔ → 영상 · 대표 그림 다시(같은 명령) ✔
