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

09-09 §3(78 ~ 79 행) · §6 인과 연쇄(178 행) · 문제 카드 `microros-baud-regression.md` 한 줄이 같은 서술을 썼다. 원문은 지우지 않고 각 자리에 이 § 를 가리키는 표시만 단다.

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
