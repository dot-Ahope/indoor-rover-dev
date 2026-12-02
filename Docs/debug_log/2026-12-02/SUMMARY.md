# 2026-12-02 — 기록 정정 두 건 (보드 IMU 미사용 이유 · 09-09 EKF 발산 서술)

로버 주행 · Jetson 실행 없음. 공개 문서끼리 어긋난 서술 두 곳을 기록 원문과 대조해 고쳤다.

## §1. 보드 IMU 를 안 쓰는 이유 — 문서마다 달랐던 것을 맞춤

| 칸 | 내용 |
|---|---|
| 본 것 | `README.md`(28 행) · `Docs/stack/fusion.md`(18 행) = "자이로가 회전에 반응하지 않아 쓰지 않는다". `PROJECT_OVERVIEW.md` §5.4 · §7.3(11-30 커밋 `0dc1441b`) = "micro-ROS 대역 · 출력 속도" 만 적고 무반응은 이력 링크로만 |
| 기록 원문 | `ekf.yaml`(09-02 커밋 `76c08343` 판부터 그대로) 31 행 위 주석: "보드 IMU는 자이로 무반응으로 제외(2026-08-26)". 카드 `Docs/issues/gyro-source-d455f.md` 한 줄: 손 회전 녹화 2 회(88.6 s · 114.7 s)에서 자이로 z \|z\| ≤ 0.041 rad/s |
| 결론 | 두 이유 모두 문서에 남긴다 — 바꾼 직접 계기 = 보드 자이로 무반응(실측, 원인 미확인), 함께 드는 이유 = micro-ROS 링크를 휠 오도메트리와 나눠 써 발행 50 Hz 로 묶임 · 카메라 IMU 200 Hz. 카메라 IMU 도 자이로 yaw 속도만, 가속도는 넣지 않음 |
| 고친 곳 | `README.md` 하드웨어 절 끝 문장 · `Docs/stack/fusion.md` '하는 일' 두 줄 · `PROJECT_OVERVIEW.md` §5.4 표 ICM-20948 행 · 선택 이유 줄 · §7.3 첫 줄('직접 계기') |
| 데이터 | `ros2_ws/src/rover_bringup/config/ekf.yaml`(커밋 `76c08343`) · `Docs/issues/gyro-source-d455f.md` · `Docs/debug_log/2026-08-26/SUMMARY.md`(판단·결정 3) |

## §2. 정정 — 09-09 "EKF 가 카메라 IMU 가속도만 적분해 8.5 m 발산" 은 그날 설정과 모순 (내 기록 실수)

09-09 §3(78 ~ 79 행) · §6 인과 연쇄(178 행) · 문제 카드 `microros-baud-regression.md` 한 줄이 같은 서술을 썼다. 모순은 [11-30 §3](../2026-11-30/SUMMARY.md) 에서 처음 찾았고 정정은 미뤄 두었던 것 — 이 § 가 그 정정이다. 원문은 지우지 않고 각 자리에 이 § 를 가리키는 표시만 단다.

| 칸 | 내용 |
|---|---|
| 하려 한 것 | 09-09 `job92` 주행에서 좌표가 1 s 에 8.5 m 튄 것(`job93`: `odom→base` [5.725, 0.618])의 기전을 한 문장으로 설명 |
| 본 것 | 같은 시각 `/wheel_odom` 이 수십 초 단위로 0 Hz(09-09 §5). EKF 가 낸 `odom→base` 만 크게 튐, `map→odom` 은 1.1 m |
| 처음 추론 | 휠 속도가 끊기자 EKF 에 남은 입력이 카메라 IMU 뿐이라, 그 가속도를 적분해 위치가 발산했다 |
| 의심한 이유 | 그날 `ekf.yaml` 은 `imu0_config` 가속도 3 축(13 ~ 15 번째)이 모두 `false` — 카메라 IMU 에서 넣는 값은 yaw 속도(인덱스 10) 하나뿐이다. 주석도 "가속도 융합 금지" 라고 적었다. 즉 '가속도만 적분' 은 설정상 일어날 수 없다 |
| 판별 시험 | `git log -- ros2_ws/src/rover_bringup/config/ekf.yaml` → 09-02 `76c08343` 뒤로 09-09 까지 바뀐 커밋 없음. `git rev-list -1 --before=2026-09-09T09:00 HEAD -- …/ekf.yaml` = `76c08343` 판을 읽음 |
| 결론 | 확실한 것은 **`/wheel_odom` 소실과 EKF 위치 8.5 m 점프가 같은 때 일어났다**는 것까지. 점프를 만든 EKF 내부 기전은 **미확인**(09-09 `outputs/` 비어 있음, `/tmp/job92.csv` 등 원천 소실 — 다시 판별할 수단이 없다). 보드율 회귀(카드의 본론)와 그 우회 결론은 이 정정과 무관하게 그대로 |
| 다음에 알아보는 법 | 'EKF 가 X 를 적분' 같은 기전 문장을 쓰기 전에 그 시각 `ekf.yaml` 의 `*_config` 를 열어 X 가 켜져 있는지 본다. 원문 출력이 없으면 기전은 '미확인' 으로 쓴다 |
| 스크립트 핵심 | 스크립트 없음 — git 명령 두 줄(아래) |
| 나온 결과 | 아래 발췌 |
| 데이터 | `ros2_ws/src/rover_bringup/config/ekf.yaml`(커밋 `76c08343`, 지금 HEAD 와 같은 판) · `Docs/debug_log/2026-09-09/SUMMARY.md` §3 · §6 · `Docs/issues/microros-baud-regression.md` §1 |

```
$ git log --format='%h %ad %s' --date=short -- ros2_ws/src/rover_bringup/config/ekf.yaml
76c08343 2026-09-02 Jetson 스택 구축 + 휠 오도 스케일 버그 교정 + Nav2 도입

$ git show 76c08343:ros2_ws/src/rover_bringup/config/ekf.yaml   (발췌)
    # 자이로 1축(로봇 yaw)만 융합. 가속도 융합 금지(바이어스 이중적분 발산, 이전 로버 EKF 2026-05-29 실측).
    imu0: /imu/data
    imu0_config: [false, false, false,
                  false, false, false,
                  false, false, false,
                  false, true,  false,
                  false, false, false]
```

- 문제 대장 색인(`Docs/issues/index/`)은 이번 커밋에서 다시 만들지 않았다 — `anal_record_index.py` 가 아직 커밋 안 된 11-20 · 11-24 · 11-30 날짜 폴더와 미추적 도구(`anal_no_progress.py`)까지 색인에 넣어, 공개 쪽에 없는 파일로 가는 링크가 생기기 때문. 그 폴더들을 커밋할 때 함께 다시 만든다. 카드 본문 수정은 색인 없이도 읽힌다.
- 같은 서술이 남은 자리: `2026-09-09/figures/day_summary_0909.html` · `2026-09-09/jobs/report_0909_body.html` 의 '결론' 줄. 게시 페이지 원본이라 그대로 두고, 이 § 가 정정 원천이다.

## §3. 첫 화면 정리 — PROJECT_OVERVIEW 다시 씀 · README 에 대문 영상 · 문제 표 · 코드 위치 (사용자: "A·B·C 진행" · "내가 준 영상 중에, 상자 피해가는 영상이랑, 좁은 서쪽 길목 목적지 찍고 돌아오는 영상 대문에 넣자.")

### §3.1 PROJECT_OVERVIEW.md v2.0
- 본 것: README 맨 끝에서 링크되는 `PROJECT_OVERVIEW.md` 가 05-14 계획 문서 그대로 — §0 작업 지침, §1 제품 정의 · 단가 · 대형 기체 사양, §2 · §8 · §9 단계 계획 · 로드맵 · 이식 계획(09-01 배너로 '범위 밖' 표시만). 옛 값도 남음: 통신 921 600 bps(지금 460 800), 휠 둘레 0.1613 m(지금 0.12533), 센서 '모델 미확인 A1/A2 · D435i/D455', 토픽 50 Hz(실측 25 / 5 / 5 / 5 / 1 Hz), 스톨 '200 ms · PWM 80 %'(지금 duty ≥ 0.60 · 600 ms), 배터리 '48 V 12 셀'(대형 기준 — 이 로버 배터리 사양은 기록 없음, `battery-power-ops` 카드).
- 한 것: 지금 구성 문서로 다시 씀(§ 번호 1 ~ 13 유지 — CLAUDE.md §10 · 카드들의 §3 · §3.4 · §4 참조가 그대로 맞게). 계획 절 삭제, 값은 `Docs/stack/*.md` · CURRENT_STACK · 카드 · URDF 에서 옮김. 새로 넣은 것: 주요 설계 결정 §7.4 ~ §7.6(nvblox · cuVSLAM · Smac), §8 진행 경과(날짜 · 기록 위치), §10 미해결을 지금 것으로. 옛 판은 git 이력(`4188b088` 까지).
- 값 출처: 라이다 스캔면 지면高 ≈ 0.211 m = `rover.urdf.xacro` base_z 0.02567 + deck_z 0.159 + lidar_dz 0.026(데크 판 하면 0.185 m 는 같은 파일 9 행 주석). 토픽 주기 = 09-09 `job118_verify.sh` 서술(카드 §2 표). 시뮬레이터는 쓰지 않음(`Docs/debug_log/*/SUMMARY.md` 에 Gazebo 0 건).

### §3.2 README 대문 영상 두 개(옛 10-07 GIF 두 개를 대신함 — 옛 파일은 `Docs/media/` 에 그대로) → §4 에서 대체(옛 GIF 는 대문에 되돌림, 이 GIF 두 개는 지움)
| 영상 | 원천 | 내용 확인 |
|---|---|---|
| `Docs/media/2026-12-02_box_return.gif`(760 × 274, 5 fps, 27 s, 7.6 MB) | `2026-10-26/videos/f2sa3_real_rviz_box_hd_x2.mp4`(git 제외, 사용자 촬영 + RViz 스타일 합본, 2 배속 — 10-26 §17.1) | 10-26 §15: 복귀 상자 실제 최소 13.2 cm, 막힘 감지 → Wait → 재계획. 5 s 간격 장면 6 장을 눈으로 봄(상자 옆을 틈을 두고 지나감) |
| `Docs/media/2026-12-02_west_corridor.gif`(680 × 434, 5 fps, 19 s = 6 배속, 7.7 MB) | 11-24 §14 에서 만든 '휴대폰 영상(10-23 f2rp4) + 같은 시각 bag 장면' 나란히 영상(116 s, 저장소 밖 개인 자료 폴더 — 저장소에는 이 GIF 만) | 11-24 §14: 영상 = f2rp4 목표 3 ~ 7 구간, bag = 15:34:32 + 영상 시각(±1 s). 20 s 간격 장면 6 장을 눈으로 봄 |

- 만든 명령(ffmpeg, 스크립트 없음 — 원문 없음, 아래 발췌가 전부). 처음 1200 · 900 px 판은 59 · 41 MB, 840 · 720 px 판은 12 · 14 MB 라 GitHub 첫 화면에 무거워 아래로 줄임:

```
ffmpeg -i f2sa3_real_rviz_box_hd_x2.mp4 -vf "fps=5,scale=760:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" box.gif
ffmpeg -i <나란히 영상 116 s> -vf "setpts=PTS/6,fps=5,scale=680:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=48:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle" west.gif
→ box.gif 7553864 B · west.gif 7651334 B
```

- 캡션의 '치명 칸 사이 0.50 m' = 10-26 §16(`Docs/debug_log/2026-10-26/outputs/drives/f2sa3/anal_corridor_gap.txt`, 10-23 과 같음). 두 영상은 기준선 구성(f2tt1 · f2tt2 · f2rr1)이 아닌 그 전 주행이라 캡션에 주행 이름 · 날짜를 적음.

### §3.3 README '주요 문제와 해결' · '직접 쓴 코드 · 고친 외부 코드'
- 문제 표 14 줄: 수치는 각 카드 원문과 대조(28.7 % · 0.06 % · 206 kB · 28 kB · 79 % · 9.5 ~ 27.9 cm · 4.81 → 0.36 m · 1.1 / 2.1 cm · ±2 cm · B0 최소 3.1 → Smac 10.8 cm). 상자 과장 줄은 '원인 판별' 까지만 적음 — 같은 지표의 전후 비교가 없고 `cuvslam-velocity-fusion` 카드는 상자 옆 여유엔 효과 없음으로 적음.
- 코드 표: 직접 쓴 Nav2 플러그인 4 개 · Jetson 노드 · 펌웨어 App, 외부 코드 패치 3 곳(slam_toolbox 포크 `2026-09-28/jobs/` · nvblox_nav2 `Docs/05_nvblox/` · Smac `Docs/06_planner/smac_fork/`). Smac 패치는 launch · config · prep 에서 쓰는 곳이 없어(grep 0) '지금 구성에서는 쓰지 않음' 으로 표시.
- 링크 점검: README 43 · PROJECT_OVERVIEW 35 개 전부 있는 파일(작업 트리 기준).

## §4. 대문 영상 다시 — 기존 GIF 유지 · 30 fps 영상 · 장면 그리기 통일(clean) (사용자: "기존 gif는 유지해라. 주행은 영상으로 프레임 좀 나오게 하고 싶었다. 그리고 옆에 시각화 툴이 일관성이 없고 구리다." · "A안 clean" · "로버 사각형을 흰색의 테두리있는 것으로" · "파란색 테두리 말고, obstacle과 같은 색으로 테두리를")
- 본 것: §3.2 의 두 GIF 는 5 fps · 48 색으로 줄인 판이고, 오른쪽 장면이 서로 다른 도구였다 — 상자 = 10-26 `fig_rviz_video`(어두운 바탕 · 원색 색표), 서쪽 = 11-24 `fig_scene` 스타일 D(축 · 눈금 있는 matplotlib 그래프). README 의 다른 그림(10-07 GIF · 기능별 페이지)도 또 다른 모양.
- 한 것:
  - README 대문에 10-07 GIF 두 개를 되돌리고, 그 아래 새 영상 두 개(대표 장면 그림 → 누르면 mp4). §3.2 GIF 두 개는 `git rm`.
  - `Docs/tools/fig_scene.py --style clean` + 그리기 부분 `Docs/tools/lib_scene_clean.py`(lib_ = import 전용): 축 없는 지도(map) 판 · 로버를 지수 평활(시정수 1.2 s)로 따라가는 창 · 전역 코스트맵 옅은 단계(`lib_rover.costmap_cmap('clean')`) · 깊이 카메라 = nvblox 슬라이스 장애물 칸 중 지금 시야(±43° · 0.3 ~ 2.0 m) 안(보라 점) · 라이다(빨강) · BT 전역 경로(초록, 바뀐 뒤 3 s 직전 경로 점선) · 지나온 길(하늘) · 차체 = 흰 채움 + 장애물과 같은 짙은 회색(#343a40) 테두리 · 앞 삼각(사용자 지정 — '너무 색이 많으면 알록달록', 처음 파랑 테두리에서 바꿈) · 위 글 상자(주행 · 시각 · 배속) · 사건 상자 · 아래 범례 · 1 m 눈금자. MPPI 궤적은 저속이라 차체 밑에 가려 뺌.
  - 글자 · 선 배율 1.45: README 폭에서 오른쪽 판이 약 450 px 로 줄어, 450 px 로 줄인 장면에서 범례 · 시각 글자가 읽히는 것을 눈으로 확인한 값(첫 판 1.0 은 안 읽힘).
  - 촬영 쪽: 상자 = `2026-10-26/videos/f2sa3_real_rviz_box_hd_x2.mp4`(git 제외) 왼쪽 1920 × 1080 에서 위 60 px(구운 한글 이름표) 자르고 4:3(1440 × 1080)으로 가운데 자름 — 4 s 간격 7 장면에서 로버 · 상자가 화면 안(한 장면 로버 오른쪽 끝 조금 걸림). 서쪽 = 사용자 휴대폰 원본(11-24 §14 와 같은 파일, 저장소 밖, 1080 × 1920 · 30 fps · 116.3 s) 3 배속. 두 쪽 이름표 `camera xN` 는 장면 쪽과 같은 글꼴(DejaVu Sans) · 크기(26 px).
- 결과(`Docs/media/`): `2026-12-02_box_return.mp4` 1680 × 720 · 30 fps · 27.0 s · 5 857 474 B(장면 810 프레임) / `2026-12-02_west_corridor.mp4` 1126 × 720 · 30 fps · 38.7 s · 5 077 037 B(장면 1160 프레임), 대표 장면 `*_poster.jpg`(재생 표시 원).
- 시각 맞춤: 상자 = 합본과 같은 구간 16:16:15 ~ 16:17:09(10-26 §17.1), 서쪽 = bag 15:34:32 + 영상 시각(±1 s, 11-24 §14).
- README 안 재생: GitHub README 는 저장소 안 mp4 를 화면에서 재생하지 않는다 — 지금은 대표 장면 그림을 누르면 mp4 파일로 감. 화면 안 재생은 GitHub 에 올린 `user-attachments` 주소가 있어야 함(사용자 결정 대기).
- 명령(원문 출력은 아래 발췌가 전부):

```
python Docs/tools/fig_scene.py <bag_f2sa3> viz_box.mp4 16:16:15 16:17:09 --style clean --speed 2 --fps 30 --px 1080 --view 1.6        --events Docs/debug_log/2026-10-26/outputs/drives/f2sa3/nav_events_ms_f2sa3.txt --title f2sa3      → frames 810
python Docs/tools/fig_scene.py <bag_f2rp4> viz_west.mp4 15:34:32 15:36:28 --style clean --speed 3 --fps 30 --px 1080 --view 1.6        --events Docs/debug_log/2026-10-23/outputs/nav_events_ms_f2rp4.txt --title f2rp4                  → frames 1160
ffmpeg -i phone_box.mp4 -i viz_box.mp4 -filter_complex "[0:v][1:v]hstack=inputs=2:shortest=1,scale=1680:-2" -r 30 -c:v libx264 -crf 24 ... 2026-12-02_box_return.mp4
ffmpeg -i phone_west.mp4 -i viz_west.mp4 -filter_complex "[0:v][1:v]hstack=inputs=2:shortest=1,scale=-2:720" -r 30 -c:v libx264 -crf 25 ... 2026-12-02_west_corridor.mp4
```
- 데이터: bag = `Docs/debug_log/2026-10-26/bags/bag_f2sa3.tgz` · `Docs/debug_log/2026-10-23/bags/bag_f2rp4.tgz`(git 제외, PC 임시 폴더에 풀어 씀), 사건 = 위 두 nav_events 파일.

## §5. 학술지 톤 시안 — 비교 뒤 A안(clean) 채택 (사용자: "학술지 톤으로 시각화 하는 것은 어떠한가?" → "시안 만들어봐" → "A안 clean")
- `fig_scene.py --style paper`(같은 `lib_scene_clean.py`): 창 고정(구간 전체 궤적 + 0.8 m 정사각) · 축 x · y (m) 1 m 눈금 · Times New Roman / STIX · Okabe–Ito 색 · 회색조 코스트맵 · 틀 범례 · '(b) Map frame — run …' · t = … s. 정지 그림 옵션 `--still HH:MM:SS[,…]`(두 스타일 공통) 추가.
- 비교판(같은 순간, 위 clean · 아래 paper, 왼쪽 같은 촬영 프레임): `figures/style_cmp_box_f2sa3.png`(16:16:57) · `figures/style_cmp_west_f2rp4.png`(15:35:31).
- 본 것: paper 는 고정 창이라 서쪽 길목 전체 모양 · 왕복 궤적이 한 번에 보이지만, README 폭(판 약 450 px)으로 줄이면 범례 · 축 글자가 약 7 px 로 거의 안 읽히고 창(4 ~ 5 m)이 커 차체 · 상자가 작다. 16:16:57 에는 상자가 카메라 시야 밖이라 두 판 모두 상자는 전역 코스트맵의 작은 치명 칸 2 개로만 보임.
- 결정: 대문 영상 = clean(사용자). paper 는 도구에 남김(정지 그림용 후보, 아직 쓰는 곳 없음).

## §6. clean 배색을 세 계열로 — 비슷한 대상 = 비슷한 색 (사용자: "다른 비슷한 대상은 비슷한 계열의 색으로 가는게 시각화에 도움이 되지 않을까?" → "진행하라")
- 바꾸기 전(§4): 전역 경로 초록 · 지나온 길 하늘 · 라이다 빨강 · 깊이 보라 · 직전 경로 회색 점선 · 사건 상자 빨강 — 색끼리 관계가 없고, 사건 상자 빨강이 라이다 빨강과 같은 무리로 읽힘.
- 바꾼 것(`fig_scene.py` clean 색 · `lib_scene_clean.py`): §4 의 색 서술은 이 § 로 대체.

| 무리 | 대상 | 색 | 같은 무리 안 구분 |
|---|---|---|---|
| 지도 · 차체 | 코스트맵 치명 칸 · 차체 테두리 | 짙은 회색 #343a40 (그대로) | — |
| 센서가 본 것 | 라이다 · 깊이 카메라(nvblox 슬라이스) | 빨강 #e03131 · 밝은 주황 #fd7e14 | 라이다 작은 원 · 깊이 조금 큰 네모 |
| 움직임 | 전역 경로 · 직전 경로 · 지나온 길 | 진한 파랑 #1864ab · 같은 색 점선(알파 0.85) · 옅은 파랑 #74c0fc | 실선 굵기 · 점선 · 밝기 |
| 사건 상자 | 'path blocked -> stop' 등 | 검정 #212529 | — |

- 범례 순서를 계열끼리 한 열로(움직임 | 센서 | 지도).
- 고른 과정(정지 그림 16:16:39 · 16:16:57 · 15:35:01 · 15:35:31, 왼쪽 전 · 오른쪽 후): 첫 판 라이다 짙은 빨강 #c92a2a 는 짙은 회색 칸 위에서 대비가 약해 #e03131 로(깊이도 #f76707 → #fd7e14 로 밝혀 간격 유지). 직전 경로를 알파 0.55 로 그리니 옅은 파랑 지나온 길과 헷갈려 0.85 로.
- 비교판: `figures/palette_cmp_families.png`(위 f2sa3 16:16:57, 아래 f2rp4 15:35:31 — 각 왼쪽 §4 판 · 오른쪽 이 판).
- 본 것(비교판): 서쪽 길목 15:35:31 에서 깊이 네모와 라이다 점이 겹치는 곳도 둘이 갈림(밝기 + 모양). 깊이 네모가 코스트맵 칸과 같은 네모라는 점은 남음 — 둘 다 격자 칸(nvblox 칸 · 코스트맵 칸)이라 모양은 사실대로 둠.
- 영상 다시: §4 와 같은 명령(같은 구간 · 배속 · px · view) → frames 810 · 1160, `Docs/media/2026-12-02_box_return.mp4` 1680×720 30 fps 27.0 s 5,909,236 B · `2026-12-02_west_corridor.mp4` 1126×720 30 fps 38.7 s 5,103,818 B, 대표 그림(_poster.jpg)도 같은 시각(13 s · 20 s)으로 다시.

## §7. 내 실수 — 공개 저장소 대문에 영상 · 대표 그림이 빠짐 (§3 · §4 · §6 의 mp4 · jpg)

| 칸 | 내용 |
|---|---|
| 하려 한 것 | 대문(README)에 대표 그림(`Docs/media/2026-12-02_*_poster.jpg`)을 누르면 mp4 가 열리게 하고, 공개 저장소 dev · main 에 올림(§3 뒤 cdb516c, §6 뒤 e2fcdeb) |
| 본 것 | push 뒤 공개 main 의 `Docs/media` 목록에 2026-12-02 파일이 0 개 — gif · png · svg 만 있음. 공개 README 12 · 15 줄은 그 mp4 · jpg 를 가리킴 → 공개 첫 화면에서 그림 두 개가 깨져 보이고 링크도 없는 파일 |
| 처음 추론 | 원본(personal)에 커밋돼 있으니 공개에도 같이 나간다 — 공개 스크립트의 제외 목록을 확인하지 않음. cdb516c 때는 push 뒤 공개 쪽 파일 확인도 안 함 |
| 의심한 이유 | 이번(§6) push 뒤 공개 쪽 파일 크기를 확인하려다 목록에 없음 |
| 판별 시험 | `private/publish_public.sh` 20 줄 `--path-glob 'Docs/media/*.mp4' --path-glob 'Docs/media/*.jpg'` — 10-07 처음부터 있던 제외(10-07 SUMMARY 277 줄 '옛 쇼케이스/mp4 제외'). 이 glob 에 걸리는 원본 파일 = 10-07 mp4 · jpg 4 개 + 오늘 4 개 |
| 결론 | 원인 확정: 공개 사본을 만들 때 Docs/media 의 mp4 · jpg 를 이력 전체에서 뺌. 공개 대문은 cdb516c(오늘 오전) 부터 그림 두 개가 깨진 상태 |
| 다음에 알아보는 법 | 공개 push 뒤 README 가 가리키는 파일이 공개 main 에 있는지 확인(raw README 의 src · href 를 contents API 목록과 대조). 새 파일 종류를 대문에 넣기 전에 publish_public.sh 제외 목록을 먼저 읽음 |
| 스크립트 핵심 | `curl -s "https://api.github.com/repos/dot-Ahope/indoor-rover-dev/contents/Docs/media?ref=main" \| grep '"name"'` · `curl -s https://raw.githubusercontent.com/dot-Ahope/indoor-rover-dev/main/README.md \| grep -n 2026-12-02` |
| 나온 결과 | 목록: 2026-10-07_corridor_to_D.gif · 2026-10-07_start_through_door.gif · 2026-11-19_{fusion,localization,mppi}.gif · 2026-11-23_{box_replan,box_seen,patrol}.gif · 2026-11-23_firmware.png · 2026-11-24_layers.svg (2026-12-02 없음). README: `12:<p align="center"><a href="Docs/media/2026-12-02_box_return.mp4"><img src="Docs/media/2026-12-02_box_return_poster.jpg" …` · `15:… 2026-12-02_west_corridor.mp4 … _poster.jpg` |
| 데이터 | 원문 없음 — 위 발췌가 전부(공개 저장소 e2fcdeb 시점 조회) |

- 고치는 길(사용자 결정 대기): ① 두 mp4 를 GitHub 에 올려 받은 `user-attachments` 주소로 대문에 넣기(대문 안에서 바로 재생, 공개 스크립트 · 이력 그대로) ② 제외 목록을 좁혀 오늘 파일만 내보내기(오늘 이후 공개 커밋 해시가 바뀌어 `--rewrite` 강제 push 필요).

## §8. §7 고침 — 대문 영상을 GitHub 첨부 주소로 (사용자: "너가 크롬 조작해서 올려라.")
- 한 것: Chrome 에서 공개 저장소 새 이슈 화면을 열고, 설명 칸에 mp4 두 개를 끌어 놓기로 올려 첨부 주소를 받음. 이슈는 만들지 않음(초안 글을 비우고 탭 닫음).
  - 상자(`Docs/media/2026-12-02_box_return.mp4`, 5,909,236 B) → `https://github.com/user-attachments/assets/29ec188a-ba33-4b50-a9eb-095ec7efdd1b`
  - 서쪽 길목(`Docs/media/2026-12-02_west_corridor.mp4`, 5,103,818 B) → `https://github.com/user-attachments/assets/fd3d72c6-2380-4086-a091-fdf9cec084d6`
- README 12 · 15 줄(대표 그림 + mp4 링크)을 위 주소 한 줄씩으로 바꿈 — GitHub 가 대문 안 재생기로 그림. 대표 그림 jpg 는 원본에 남김(공개 사본에는 §7 대로 안 나감).
- 본 것(올린 직후): 로그인한 브라우저에서는 주소가 S3 파일로 열림. 로그인 없이 `curl -sL` 하면 두 주소 모두 `404 9` B — 이슈를 올리지 않은 첨부라 아직 공개가 아닌 것으로 추정(미확인). 공개 push 뒤 로그인 없이 다시 확인해 결과를 아래에 적음.
- 공개 push 뒤 확인(공개 main ba79915, 로그인 없이): 첨부 주소 자체는 여전히 `404 9` B 이지만, 공개 대문 HTML 에는 `<video src="https://private-user-images.githubusercontent.com/…mp4?jwt=…" controls muted>` 두 개가 들어가고, 그 서명 주소를 로그인 없이 받으면 `200 5909236 video/mp4` · `200 5103818 video/mp4`(원본 크기와 같음) → 대문 안 재생 됨. 직접 주소의 404 는 GitHub 가 저장소 페이지 안에서만 서명 주소를 내주는 방식이라서로 추정(미확인) — 대문 재생에는 상관없음.

## §9. 대문 영상 설명 두 줄 지움 (사용자: "설명은 지우는게 좋지 않겠나? AI티가 나는 것 같다.")
- README 대문 두 영상 밑의 긴 설명(화살표 · 괄호로 이은 한 문장)을 지움. 주행 이름 · 배속은 영상 왼쪽 위 글 상자에 있음. 지운 수치(상자 실제 최소 여유 13.2 cm, 서쪽 길목 치명 칸 사이 0.50 m)는 원래 기록(2026-10-26 f2sa3 · 2026-10-23 f2rp4)에 그대로 있음.
- 10-07 GIF 밑 한 줄 설명은 그대로 둠(이번 지시 범위 밖).
