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

### §3.2 README 대문 영상 두 개(옛 10-07 GIF 두 개를 대신함 — 옛 파일은 `Docs/media/` 에 그대로)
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
