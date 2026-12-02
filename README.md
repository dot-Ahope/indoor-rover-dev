# Indoor Rover

궤도 로버의 실내 자율주행 스택이다. STM32F405 펌웨어(micro-ROS)부터 Jetson 위의 위치추정 · 장애물 인식 · Nav2 주행까지 ROS 2 Humble 로 묶었다.
사람이 다니는 사무실에서 실물로 시험한다 — 같은 구성으로 8 목표 순회 연속 3 회 완주(8/8, 접촉 0).

<p align="center">
  <img src="Docs/media/2026-10-07_start_through_door.gif" width="49%"/>
  <img src="Docs/media/2026-10-07_corridor_to_D.gif" width="49%"/>
</p>
<p align="center"><sub>왼쪽: 실제 촬영 · 오른쪽: 같은 시각 ROS 2 bag(로컬 코스트맵 · 라이다 · 계획 경로 · 궤적), 3 배속</sub></p>

<p align="center"><a href="Docs/media/2026-12-02_box_return.mp4"><img src="Docs/media/2026-12-02_box_return_poster.jpg" width="95%"/></a></p>
<p align="center"><sub>▶ 영상(30 fps, 27 s) — 복귀 길의 낮은 상자(라이다 스캔면 아래): 깊이 카메라로만 잡혀 막힘 판정 → 잠깐 멈춤 → 재계획 → 비켜 감(실제 최소 여유 13.2 cm). 왼쪽 실제 촬영 · 오른쪽 같은 시각 지도(전역 코스트맵 · 라이다 · 깊이 카메라 · 전역 경로), 2 배속(2026-10-26 f2sa3)</sub></p>

<p align="center"><a href="Docs/media/2026-12-02_west_corridor.mp4"><img src="Docs/media/2026-12-02_west_corridor_poster.jpg" width="80%"/></a></p>
<p align="center"><sub>▶ 영상(30 fps, 39 s) — 좁은 서쪽 길목(치명 칸 사이 0.50 m) 끝 목표까지 들어갔다가 돌아서 나옴. 왼쪽 휴대폰 촬영 · 오른쪽 같은 시각 지도, 3 배속(2026-10-23 f2rp4)</sub></p>

## 구성

<p align="center"><img src="Docs/media/2026-11-24_layers.svg" width="95%"/></p>

## 하드웨어

| 부분 | 부품 | 비고 |
|---|---|---|
| 차체 | WT-600 강철 궤도 섀시(스키드스티어) | 500 × 330 × 115 mm, 트랙 게이지 0.245 m |
| 구동 | CHR-GM37-BLDC3650 1:90 × 2(드라이버 내장) | FG 펄스 542 / 휠 1 회전, PWM 20 kHz |
| 제어 보드 | STM32F405RGT6 | FreeRTOS + micro-ROS |
| 연산 | Jetson Orin Nano Super | Ubuntu 22.04 · JetPack 6 · ROS 2 Humble |
| 라이다 | RPLidar S2L(2D) | |
| 깊이 카메라 | RealSense D455f | 깊이 · IR 영상 · 내장 IMU |
| 통신 | UART → CH340 → USB | 460 800 bps |

위치추정 · 제어에 쓰는 센서는 라이다 · 깊이 카메라 · 휠 엔코더 셋이다. 보드 IMU(ICM-20948)는 쓰지 않는다 — 자이로가 회전에 반응하지 않았고(실측, 원인 미확인), micro-ROS 링크를 휠 오도메트리와 나눠 써야 해 발행률도 50 Hz 로 묶인다. 대신 카메라 IMU(200 Hz)의 자이로만 EKF 에 넣고, 가속도는 넣지 않는다.

## 소프트웨어 스택

| 층 | 쓰는 것 | 하는 일 | |
|---|---|---|---|
| 펌웨어 | FreeRTOS · micro-ROS client | `/cmd_vel` → 바퀴 속도(PID + 피드포워드) → PWM, FG 펄스 → `/wheel_odom`, 스톨 감시 · `/cmd_vel` 500 ms 끊김 정지 | [자세히](Docs/stack/firmware.md) |
| 통신 | micro_ros_agent(Docker) · Fast DDS | 보드 ↔ Jetson UART 460 800 bps, Jetson 안 DDS(UDP · 카메라 ↔ cuVSLAM 은 공유 메모리) | [자세히](Docs/stack/firmware.md) |
| 센서 융합 | robot_localization EKF · Isaac ROS cuVSLAM | 휠 속도 + D455f 자이로 + cuVSLAM 병진 속도 → `odom` | [자세히](Docs/stack/fusion.md) |
| 위치 추정 | slam_toolbox(포크) | 저장 지도 `office_v3` 위에서 `map → odom` 보정. 제자리 회전 중 스캔도 처리하도록 조건 한 줄 수정 | [자세히](Docs/stack/localization.md) |
| 장애물 인식 | Isaac ROS nvblox(GPU) · 라이다 | 깊이 영상 3D 재구성 → 로컬 · 전역 코스트맵 층. 라이다보다 낮은 물체까지 | [자세히](Docs/stack/obstacles.md) |
| 계획 · 제어 | Nav2: Smac Hybrid-A*(실패 시 NavFn) · MPPI | 목표마다 한 번 계획, 경로가 막혔을 때만 재계획 | [자세히](Docs/stack/navigation.md) |
| 직접 작성(C++) | BT 조건 `PathBlockedAhead` · BT 노드 `CopyPath` · 복구 동작 `MonotoneEscape` | 새로 생긴 막힘만 재계획 · 경로 끝 방향 유지 · 장애물과의 거리가 줄지 않는 쪽으로 탈출 | [자세히](Docs/stack/navigation.md) |
| 안전(Jetson) | `nav_guard` | PC · Wi-Fi 가 끊겨도 목표 시간 · 45 s 무진행 한도를 넘으면 모든 목표 취소 · 정지 | [자세히](Docs/stack/navigation.md) |
| 운용 도구 | `prep_patrol.sh` · `chk_prep.py` · 러너 | 스택 기동 · 상태 확인(수명 주기 · TF · 파라미터 · 출발 위치) · 목표 순회 · bag 기록 | [도구 목록](Docs/tools/README.md) |

<p align="center"><img src="Docs/media/2026-11-23_patrol.gif" width="60%"/><br/><sub>사무실 8 목표 순회 한 번(f2rr1, 40 배속)</sub></p>

## 주요 문제와 해결

실물에서 만난 문제 중 구성을 바꾼 것들이다. 각 카드에 증상 → 가설 → 판별 → 조치와 원자료 위치가 있다.

| 층 | 문제 | 해결 · 결과 | 근거 |
|---|---|---|---|
| 펌웨어 | 막힌 바퀴가 14 ~ 28 mm/s 로 돈다고 보고돼 스톨이 감지되지 않음 | 펄스 주기 20 ms = PWM 주기 → 이전 모터용 50 Hz 설정을 20 kHz 로. 막힌 바퀴 펄스 0, duty–속도 관계가 직선이 되고 데드밴드 소멸 | [motor-pwm-50hz](Docs/issues/motor-pwm-50hz.md) |
| 펌웨어 | 부하로 잠깐 못 움직인 바퀴까지 래치 → 보드 리셋 전까지 Nav2 정지 | 판정에 넣은 duty ≥ 0.60 추가, 1.5 s 뒤 자동 복구 · 10 s 안 3 회면 래치 | [stall-latch](Docs/issues/stall-latch.md) |
| 펌웨어 | 직진 거리가 28.7 % 더 나옴 | 라이다로 앞벽 거리를 기준 삼아 휠 둘레 재보정 → 직진 150 cm 오차 0.06 % | [wheel-odom-scale-slip](Docs/issues/wheel-odom-scale-slip.md) |
| 통신 | 2 Mbps 에서 `/wheel_odom` 이 사라지고 좌표가 1 초에 8.5 m 튐 | 구간마다 보낸 · 받은 개수를 세어 보드 · agent 를 지우고 CH340 구간으로 좁힘 → 460 800 bps 에서 70 s 무손실(회귀 원인은 미확정) | [microros-baud-regression](Docs/issues/microros-baud-regression.md) |
| 통신 | 주행 중 `/tf` 수신 50 → 5 ~ 20 Hz, Nav2 중단 | 패킷 캡처: 디버그용 MPPI 궤적 206 kB + reliable 로 받던 bag 기록기 → 확인 요청 폭주(늘어난 패킷의 79 %). 궤적 28 kB · 기록기만 best effort | [network-saturation-mppi-viz](Docs/issues/network-saturation-mppi-viz.md) |
| 통신 | `pkill -9` 뒤 EKF 는 살아 있는데 퍼블리셔 0 | 공유 메모리 잠금 파일 잔재 — SIGTERM 15 s 뒤 남은 것만 `-9` 로 규약화 | [dds-shm-incident](Docs/issues/dds-shm-incident.md) |
| 통신 | Wi-Fi 끊김 · IP 변경 뒤 노드가 서로 안 보이고 SSH 로 돌던 스크립트가 죽음 | 러너를 Jetson 안에서 독립 실행 | [jetson-wifi-link](Docs/issues/jetson-wifi-link.md) |
| 위치 추정 | 제자리 회전 180° 마다 중심이 10 ~ 27 cm 옆으로 밀리는데 EKF 가 못 봄 | rf2o(라이다 정합)는 사람이 시야를 가리면 9.5 ~ 27.9 cm 오차라 기각 → cuVSLAM 병진 속도 융합. 순회 중 SLAM 과의 최대 차이 4.81 → 0.36 m | [rf2o-gates-people](Docs/issues/rf2o-gates-people.md) · [cuvslam-velocity-fusion](Docs/issues/cuvslam-velocity-fusion.md) |
| 위치 추정 | slam_toolbox 가 제자리 회전 중 스캔을 모두 버림 | 처리 조건을 '이동 거리 또는 회전각' 으로 고친 포크 — 회전 11 번에서 밀림을 평균 1.1 · 최대 2.1 cm 오차로 추적, 정지 CPU 는 원본과 같음 | [slam-fork-rotation](Docs/issues/slam-fork-rotation.md) |
| 위치 추정 | 지도 속 장애물이 2 ~ 8 cm 당겨 보임(이동 거리에 비례) | 센서 데크 yaw −2.68° 장착 오차를 벽에 붙여 재고 URDF 보정 → 로컬 · 전역 지도 상자 차이 ±2 cm | [sensor-deck-yaw](Docs/issues/sensor-deck-yaw.md) |
| 장애물 | 카메라 장애물이 두 축 모두 한 칸(5 cm)씩 밀려 그려짐 | nvblox_nav2 플러그인의 칸 번호 `round` → `floor`(로컬 패치) | [nvblox-layer-round-floor](Docs/issues/nvblox-layer-round-floor.md) |
| 장애물 | 프로젝터를 끈 뒤 맨바닥 유령 칸이 출입구를 막음 | 깊이 프리셋 High Accuracy(맨바닥 칸 0, 상자 칸은 절반) + 통합 거리 2.0 m(복귀 때 상자 놓침 해소) | [ghost-cells-depth-preset](Docs/issues/ghost-cells-depth-preset.md) |
| 장애물 | 회전하며 본 상자가 돌아올 때 5 ~ 10 cm 크게 찍힘 | nvblox 설정 A/B 로는 줄지 않음 → 회전 중 본 칸의 odom 기억이 미끄러짐만큼 밀린 것으로 판별 | [box-exaggeration-source](Docs/issues/box-exaggeration-source.md) |
| 계획 | NavFn 이 차체를 내접원으로 봐 모서리가 상자에 붙는 경로 | 차체 모양으로 충돌을 검사하는 Smac Hybrid-A* — 상자 옆 실제 최소 여유 3.1 → 10.8 cm | [smac-hybrid-adoption](Docs/issues/smac-hybrid-adoption.md) |

## 직접 쓴 코드 · 고친 외부 코드

| 무엇 | 위치 |
|---|---|
| Nav2 플러그인(C++): 막힘 조건 · 경로 복사 BT 노드 · 탈출 복구 동작 | [`ros2_ws/src/rover_navigation/src/`](ros2_ws/src/rover_navigation/src/) — `path_blocked_ahead_condition.cpp` · `copy_path_action.cpp` · `monotone_escape_behavior.cpp`(+ 꺼 둔 MPPI 크리틱 `clearance_band_critic.cpp`) |
| Jetson 노드(Python): 안전 감시 · cuVSLAM 속도 변환 · 라이다 빔 시각 보정 · 센서 컨디셔너 | [`ros2_ws/src/rover_bringup/scripts/`](ros2_ws/src/rover_bringup/scripts/) — `nav_guard.py` · `vslam_twist.py` · `scan_deskew.py`, C++ [`sensor_conditioner.cpp`](ros2_ws/src/rover_bringup/src/sensor_conditioner.cpp) |
| 펌웨어 App · HAL · Driver · micro-ROS 층 | [`firmware/rover_jupiter_fw/App/`](firmware/rover_jupiter_fw/App/) |
| slam_toolbox 포크(회전 중 스캔 처리) | [`slam_toolbox_rover_fork.patch`](Docs/debug_log/2026-09-28/jobs/slam_toolbox_rover_fork.patch) |
| nvblox_nav2 칸 번호 수정 | [`nvblox_nav2_rover.patch`](Docs/05_nvblox/nvblox_nav2_rover.patch) |
| nav2_smac_planner 시험용 수정(해석 확장 비용 상한 이식 · 탐색 과정 덤프) — 지금 구성에서는 쓰지 않음 | [`Docs/06_planner/smac_fork/`](Docs/06_planner/smac_fork/) |
| 운용 · 분석 · 그림 도구 | [`Docs/tools/`](Docs/tools/README.md) |

## 저장소 구조

```
firmware/rover_jupiter_fw/   STM32F405 CubeMX 프로젝트 — 우리 코드는 App/(app · hal · drivers · microros)
ros2_ws/src/
  rover_description/         URDF
  rover_bringup/             센서 · EKF · SLAM · cuVSLAM · micro-ROS agent launch
  rover_navigation/          Nav2 설정 · nvblox launch · BT · 복구 플러그인(src/)
Docs/
  stack/                     층별 설명
  04_navigation/             지금 구성(CURRENT_STACK) · 시험 코스 · 게이트
  issues/                    문제 대장(문제별 증상 → 가설 → 판별 → 조치)
  debug_log/<날짜>/          실험 기록(SUMMARY · 스크립트 · 원문 출력)
  tools/                     상시 도구
```

## 문서

- [`Docs/04_navigation/CURRENT_STACK.md`](Docs/04_navigation/CURRENT_STACK.md) — 지금 구성의 값 · 그 값을 정하는 파일 · 근거
- [`Docs/04_navigation/TEST_COURSE_AND_GATES.md`](Docs/04_navigation/TEST_COURSE_AND_GATES.md) — 시험 코스 · 출발 게이트 · 주행 절차
- [`Docs/issues/ISSUES.md`](Docs/issues/ISSUES.md) — 문제 대장
- [`Docs/INDEX.md`](Docs/INDEX.md) — 단계별 계획 · 결과 문서 색인
- [`Docs/debug_log/`](Docs/debug_log/) — 실험 기록(작업 규약 = [`README.md`](Docs/debug_log/README.md))
- [`PROJECT_OVERVIEW.md`](PROJECT_OVERVIEW.md) — 하드웨어 · 설계 결정(옛 계획 포함)
