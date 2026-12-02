# Indoor Rover — 하드웨어 · 시스템 구성 · 설계 결정

| 항목 | 값 |
|---|---|
| 문서 ID | ROVER-DOC-001 |
| 버전 | 2.0 (2026-12-02) |
| 구분 | 개인 프로젝트 |
| 목적 | 하드웨어 사양, 시스템 구성, 주요 설계 결정과 근거 |

**목표**: 궤도 로버의 소프트웨어 스택(펌웨어 → 센서 융합 → SLAM → 자율주행)을 소형 실물 플랫폼에서 끝까지 만들고, 사람이 다니는 사무실에서 검증한다. 과정 · 수치 · 근거는 기록으로 남긴다.

지금 쓰는 값(파라미터 · launch 인자)의 단일 출처는 [`Docs/04_navigation/CURRENT_STACK.md`](./Docs/04_navigation/CURRENT_STACK.md) 다. 이 문서는 '무엇을 · 왜' 를 적고, 값이 어긋나면 CURRENT_STACK 과 설정 파일이 맞다.

---

## 1. 결과 요약

- 사무실 8 목표 순회를 같은 구성으로 연속 3 회 8/8, 주행 중 TF 실패 0, 접촉 0(f2tt1 · f2tt2 · f2rr1 — [`TEST_COURSE_AND_GATES.md`](./Docs/04_navigation/TEST_COURSE_AND_GATES.md)).
- 출발점 앞 라이다보다 낮은 상자를 깊이 카메라(nvblox)로만 보고 피해 감.
- 층별 설명은 [`README.md`](./README.md) 와 `Docs/stack/`.

## 2. 관련 문서

| 문서 | 내용 |
|---|---|
| [`Docs/04_navigation/CURRENT_STACK.md`](./Docs/04_navigation/CURRENT_STACK.md) | 지금 구성의 값 · 정하는 파일 · 근거 |
| [`Docs/04_navigation/TEST_COURSE_AND_GATES.md`](./Docs/04_navigation/TEST_COURSE_AND_GATES.md) | 시험 코스 · 출발 게이트 · 주행 절차 |
| [`Docs/01_firmware/FIRMWARE_DEV_PLAN.md`](./Docs/01_firmware/FIRMWARE_DEV_PLAN.md) | F405 펌웨어 구조 · FreeRTOS 태스크 · micro-ROS 토픽 · 단계(F0 ~ F8) |
| [`Docs/issues/ISSUES.md`](./Docs/issues/ISSUES.md) | 문제 대장(문제별 증상 → 가설 → 판별 → 조치) |
| [`Docs/debug_log/README.md`](./Docs/debug_log/README.md) | 기록 · 실험 규약 |
| [`Docs/02_hardware/rover.urdf`](./Docs/02_hardware/rover.urdf) | 센서 위치 · 근거(주석) |

---

## 3. 하드웨어

### 3.1 차체 — WT-600 강철 궤도 섀시
- 스키드스티어 궤도, 약 500 × 330 × 115 mm, 자중 8.5 kg(적재 ≤ 30 kg, 판매 사양). 지면 → 상판 105 mm 실측(2026-08-27).
- **트랙 게이지**(트랙 중심 간): **0.245 m 실측**(2026-08-27, 세 방법 수렴). 판매 사양 전폭 330 mm 로 계산한 0.29 m 는 트랙 가이드를 포함한 값이라 폐기.
- **유효 게이지**: 궤도가 미끄러지는 만큼 계산보다 덜 돈다 → 펌웨어 `WHEEL_BASE_M` 은 자이로 기준 회전 시험으로 잰 유효값 **0.443 m**(7 회 중앙값, 회전 속도와 상관없음). 바닥에 따라 달라진다(다른 지점 평균 0.414). → [`Docs/stack/firmware.md`](./Docs/stack/firmware.md)
- 데크 정적 기울기 3.5° 전고후저(실측 2026-08-27) — 상판에 직접 단 것(보드 IMU)에 영향, URDF pitch −0.0611 반영. 센서 데크는 다리 절삭으로 수평.
- 센서 데크 yaw −2.68° 장착 오차를 2026-09-18 에 재서 URDF 에 보정. → [`Docs/issues/sensor-deck-yaw.md`](./Docs/issues/sensor-deck-yaw.md)

### 3.2 제어 보드 — STM32F405RGT6 보드(Jupiter R1.4, 하드웨어 수정본)
- **MCU**: STM32F405RGT6(Cortex-M4F 168 MHz, FPU, 1 MB Flash, 192 KB RAM). F103RCT6 에서 교체 — 핀은 62/64 동일, VCAP 2 핀(31 · 47)만 하드웨어 수정. → [`FIRMWARE_DEV_PLAN.md §2`](./Docs/01_firmware/FIRMWARE_DEV_PLAN.md)
- 보드 IMU ICM-20948 · 자기계 RM3100 — **지금 미사용**(§5.4).
- 보드의 AM2861 모터 드라이버 채널 — 드라이버 내장 모터로 바꾼 뒤 미사용.
- USB-UART CH340N(Jetson 연결), CAN · RS485(미사용), OLED 헤더(SSD1306).

### 3.3 모터 — CHR-GM37-BLDC3650 1:90 × 2 (드라이버 내장, 2026-08-26 교체)

| 항목 | 값 |
|---|---|
| 정격 | DC 12 V, 최대 7 W, 정격 전류 ≤ 0.85 A(무부하 ≤ 200 mA), 정격 토크 11 kg·cm |
| 속도 | 무부하 45 RPM / 정격 37 RPM |
| 구동 | 내장 드라이버 — PWM duty 속도선 + 방향선. **PWM 20 kHz**(2026-09-07 50 Hz 오적용 정정) |
| 피드백 | 3 상 홀 → FG 펄스(방향 없음), 휠 1 회전 **542 펄스 실측** |
| 과전류 보호 | **미확인** — 판매 페이지 · 문서에서 확인 불가. 그래서 펌웨어 스톨 감지가 1 차 보호(§6.4) |

교체 이력: JGB37-520 30:1 DC → 드라이버 내장형 56:1(2026-07-08) → 1:90(지금).

**보정 값**(지금, 근거 → [`Docs/stack/firmware.md`](./Docs/stack/firmware.md) · CURRENT_STACK §2.5)
- 휠 둘레 **0.12533 m** — 라이다로 앞벽 거리를 기준 삼아 보정(08-26 의 0.1613 m 는 1.287 배 과대였음). 직진 150 cm 오차 0.06 %.
- 피드포워드 duty = 0.34 + 5.8 · v (+ PID), 최소 바퀴 지령 8 mm/s.
- 최고 속도: 바퀴 0.085 m/s, 회전 0.384 rad/s.
- ⚠ 2026-09-07 이전 모터 수치는 PWM 50 Hz 조건 — 쓰지 않는다. → [`Docs/issues/motor-pwm-50hz.md`](./Docs/issues/motor-pwm-50hz.md)

### 3.4 연산 — Jetson Orin Nano Super Developer Kit
- Ubuntu 22.04 · JetPack 6 · ROS 2 Humble. micro_ros_agent · Isaac ROS(nvblox · cuVSLAM)는 Docker 컨테이너.
- 전원: 제어 보드의 12 V Orin 라인(정격 9 ~ 19 V 의 하한) — 로버 배터리가 떨어지면 Jetson 도 함께 꺼진다. → [`Docs/issues/battery-power-ops.md`](./Docs/issues/battery-power-ops.md)

### 3.5 센서

| 센서 | 모델 | 장착 · 쓰임 |
|---|---|---|
| 2D 라이다 | RPLidar S2L | 센서 데크 위. 스캔면 지면高 ≈ 0.211 m(URDF: 0.02567 + 0.159 + 0.026, 데크 판 하면 0.185 m). SLAM · 로컬/전역 코스트맵 |
| 깊이 카메라 | Intel RealSense D455f | 깊이 → nvblox(장애물), IR 스테레오 → cuVSLAM(병진 속도), 내장 IMU 자이로 → EKF. 프로젝터는 상시 끔(cuVSLAM 때문) |
| 휠 엔코더 | 모터 FG 펄스 | `/wheel_odom` |

위치 추정 · 제어에 쓰는 센서는 이 셋뿐이다.

### 3.6 배터리 · 전원
- 12 V 계열 한 개가 모터 · 제어 보드 · Jetson 을 모두 먹인다. 기록된 전압 11.7 ~ 12.1 V(보드 `/battery`).
- 셀 화학 · 용량 · 방전 차단 전압은 **미확인**. 운용 규칙(작업 전 충전 확인, 스크립트마다 전압 출력)으로 대응. → [`Docs/issues/battery-power-ops.md`](./Docs/issues/battery-power-ops.md)

---

## 4. 하드웨어 문제와 처리 상태

| 문제 | 상태 |
|---|---|
| 모터 드라이버 과전류 보호 사양 미확인 | 펌웨어 스톨 감지 · 래치로 대응(§6.4). 출처 불명이던 '3 A' 표기는 2026-09-03 삭제 |
| 모터 PWM 50 Hz 오적용(막힌 바퀴가 도는 것으로 보고 → 스톨 미감지) | 2026-09-07 20 kHz 로 정정, 이후 수치 재측정 → [`motor-pwm-50hz`](./Docs/issues/motor-pwm-50hz.md) |
| 보드 ICM-20948 자이로 무반응 | 카메라 IMU 로 대체, 보드 쪽 원인 미확인 → [`gyro-source-d455f`](./Docs/issues/gyro-source-d455f.md) |
| Jetson 12 V 공급(정격 하한) | 저전압 때 Jetson 이 꺼짐 — 운용 규칙만, 하드웨어 대책 없음 |
| 센서 데크 yaw −2.68° | URDF 보정(2026-09-18). 데크를 다시 조립하면 재측정 |
| 궤도 미끄러짐(제자리 회전 180° 당 10 ~ 27 cm 옆 밀림) | 차체 특성 — cuVSLAM 병진 속도 융합으로 추정 쪽에서 대응(§7.5) |

---

## 5. 소프트웨어 구성

### 5.1 시스템 구성

```
 STM32F405 (FreeRTOS + micro-ROS client)
   /cmd_vel → 좌우 바퀴 속도 → 피드포워드 + 100 Hz 속도 PID → PWM 20 kHz
   FG 펄스 → /wheel_odom · 스톨 감시 · /cmd_vel 500 ms 워치독
        │  UART 460 800 bps → CH340 → USB
        ▼
 Jetson Orin Nano (ROS 2 Humble, Fast DDS)
   micro_ros_agent(Docker)
   센서 융합   robot_localization EKF ← 휠 속도 + D455f 자이로 yaw + cuVSLAM 병진 속도 → odom
   위치 추정   slam_toolbox(포크, 저장 지도 office_v3) → map→odom
   장애물      Isaac ROS nvblox(GPU, 깊이 3D 재구성) + 라이다 → 로컬 · 전역 코스트맵
   계획 · 제어 Nav2: Smac Hybrid-A*(실패 시 NavFn) · MPPI · 직접 쓴 BT 노드 · 복구 동작
   안전        nav_guard(목표 시간 · 무진행 한도 넘으면 전체 취소)
```

그림: [`Docs/media/2026-11-24_layers.svg`](./Docs/media/2026-11-24_layers.svg)

### 5.2 펌웨어 계층
```
App      app/      speed_controller · odometry · safety_monitor · imu_processor · cli/display 태스크
HAL      hal/      i_motor_driver · i_encoder · i_imu · i_magnetometer (인터페이스)
Driver   drivers/  integrated_bldc_driver · fg_encoder_driver · icm20948 · battery_adc · ssd1306 …
Comm     microros/ microros_task · microros_transport(UART 링 버퍼)
```
원칙: MCU · 드라이버 · 통신이 바뀌어도 App 층은 그대로 둔다. 모터를 DC → 드라이버 내장 BLDC 로 바꿀 때 Driver 층에 `integrated_bldc_driver` · `fg_encoder_driver` 를 더했다. 태스크 구성은 [`FIRMWARE_DEV_PLAN.md §3`](./Docs/01_firmware/FIRMWARE_DEV_PLAN.md).

### 5.3 보드 토픽(micro-ROS)

| 토픽 | 타입 | 주기(실측) |
|---|---|---|
| `/cmd_vel` | `geometry_msgs/Twist` | 구독(Nav2) |
| `/wheel_odom` | `nav_msgs/Odometry` | 25 Hz |
| `/imu/data_raw` · `/imu/mag` | `sensor_msgs/Imu` · `MagneticField` | 5 Hz(미사용, 대역 절약으로 낮춤) |
| `/rover/status` | `diagnostic_msgs/DiagnosticArray` | 5 Hz |
| `/battery` | `sensor_msgs/BatteryState` | 1 Hz |

주기는 460 800 bps 링크 예산(합계 약 22 kB/s)에 맞춘 값 — 2026-09-09 실측(`odom 25.005 / imu 5.000 / mag 5.000 / status 5.000 / battery 1.000`). → [`Docs/issues/microros-baud-regression.md`](./Docs/issues/microros-baud-regression.md)

### 5.4 IMU 전략
| IMU | 용도 | 비고 |
|---|---|---|
| RealSense D455f 내장 | **EKF 자이로 소스**, 200 Hz | Jetson USB 경로라 펌웨어를 거치지 않음 → 바이어스 · covariance 는 Jetson `sensor_conditioner` 가 처리 |
| ICM-20948 (보드) | 미사용 | 자이로가 회전에 반응하지 않음(2026-08-26 ~ 27 손 회전 녹화 2 회, \|z\| ≤ 0.041 rad/s, 원인 미확인). 또 micro-ROS 링크를 휠 오도메트리와 나눠 써야 해 발행률이 묶임 |
| RM3100 (보드) | 미사용 | — |

선택 이유: 보드 자이로 무반응(실측 — 바꾼 직접 계기) · 출력 속도(카메라 IMU 200 Hz, 다운샘플 안 함) · micro-ROS 대역 절약. 카메라 IMU 도 자이로 yaw 속도만 넣고 가속도는 넣지 않는다(바이어스 이중 적분 발산). 근거 · 이력은 §7.3.

---

## 6. 통신

### 6.1 보드 ↔ Jetson
- F405 USART1 → CH340N → USB → Jetson(`/dev/rover`, WCH 벤더 드라이버).
- **460 800 bps**(보드 `usart.c` override · agent `-b 460800`, 양쪽 일치 필수). 설계값 2 Mbps 에서 2026-09-09 `/wheel_odom` 이 사라져 낮춤 — 2026-08-27 엔 같은 2 Mbps 가 정상이었던 **회귀**이고 원인은 미확정. → [`microros-baud-regression`](./Docs/issues/microros-baud-regression.md)

### 6.2 구조
- F405 가 micro-ROS client 로 직접 ROS 2 노드가 된다 → Jetson 은 `micro_ros_agent` 만 띄우고 변환 노드가 없다.
- 펌웨어는 부팅 뒤 agent 와 세션을 한 번만 맺는다 — agent 를 다시 띄우면 보드 리셋. → [`board-link-microros-session`](./Docs/issues/board-link-microros-session.md)

### 6.3 Jetson 안 DDS
- Fast DDS UDP 전용. 예외: 카메라 ↔ cuVSLAM 은 공유 메모리(IR 영상 307 kB 가 UDP 버퍼보다 큼). → [`camera-container-shm`](./Docs/issues/camera-container-shm.md) · [`dds-shm-incident`](./Docs/issues/dds-shm-incident.md)
- 디버그용 MPPI 궤적 발행(206 kB)이 /tf 수신을 무너뜨린 적이 있어 28 kB 판(`mppi_viz:=lite`)만 쓴다. → [`network-saturation-mppi-viz`](./Docs/issues/network-saturation-mppi-viz.md)

### 6.4 안전 메커니즘(펌웨어)
- `/cmd_vel` 500 ms 미수신 → 모터 정지.
- 스톨: 넣은 duty ≥ 0.60 인 바퀴가 600 ms 동안 3 mm 미만 이동 → 목표 0 · PID 초기화 · 출력 차단 → 1.5 s 뒤 자동 복구, 10 s 안에 3 회면 리셋까지 래치. → [`stall-latch`](./Docs/issues/stall-latch.md)
- 적분 와인드업 클램프.
- 안전 판단은 펌웨어가 한다 — Jetson 쪽 응답성은 믿지 않는다. Jetson 의 `nav_guard` · 정체 감시는 보조.

---

## 7. 주요 설계 결정

### 7.1 왜 PX4/ArduPilot 을 쓰지 않는가?
- 스택을 직접 만드는 것이 이 프로젝트의 목적이다. 실내 SLAM 은 GPS 를 전제한 비행 제어기 구조와도 맞지 않는다.

### 7.2 왜 micro-ROS 인가? (자체 시리얼 프로토콜에서 바꿈)
- 처음엔 F103 RAM(48 KB) 한계로 자체 바이너리 프로토콜을 설계했다(`Docs/01_firmware/legacy/ROVER_SERIAL_PROTOCOL_v1.0.md`, 폐기).
- F405(192 KB RAM)로 바꾸며 micro-ROS 로: 보드가 직접 ROS 2 노드 → Jetson 변환 노드 · 양쪽 메시지 정의 맞추기가 없어지고, 보드 · MCU 가 바뀌어도 토픽 구조는 그대로다.
- 대가: 표준 메시지 직렬화가 커서 대역을 많이 쓴다 → 발행률을 보수적으로(§5.3).

### 7.3 왜 카메라 IMU 를 쓰는가?
- 직접 계기: 보드 ICM-20948 자이로가 회전에 반응하지 않았다(실측 — 손 회전 녹화 2 회에서 \|z\| ≤ 0.041 rad/s). 보드 쪽 원인은 미확인
- 출력 속도: 카메라 IMU 200 Hz 를 그대로 EKF 에 넣음. 보드 IMU 는 micro-ROS 대역 때문에 발행률이 묶임
- 대역: 보드 IMU 를 빼면 micro-ROS 링크를 휠 오도메트리 · 상태 발행에 씀
- 대가: USB 경로라 Linux USB 스택 지터(1~10 ms)가 있고, 엔코더와 같은 MCU 동기 샘플링 이점은 잃음 — 보드 IMU 복귀를 검토할 때의 기준
- 이력: 초기 계획은 보드 ICM-20948 메인(위 동기 샘플링 이점). 2026-08-27 카메라 IMU 로 변경 — 경위 [`Docs/issues/gyro-source-d455f.md`](./Docs/issues/gyro-source-d455f.md)

### 7.4 왜 nvblox 인가? (STVL 에서 바꿈)
- 라이다(스캔면 ≈ 0.21 m)보다 낮은 물체는 깊이 카메라로만 보인다. 처음엔 STVL(깊이 복셀 층)을 썼고, GPU 에서 3D 재구성하는 Isaac ROS nvblox 로 옮겼다. 같은 코스 비교에서 코스트맵 상자 여유 STVL 9.3 · 11.7 cm → nvblox 12.3 · 13.4 · 14.6 cm.
- 5 cm 복셀, 바닥 위 0.06 ~ 0.30 m 만 코스트맵에 넣는다. 플러그인 칸 번호 결함(`round` → `floor`)은 로컬 패치. → [`Docs/stack/obstacles.md`](./Docs/stack/obstacles.md)

### 7.5 왜 cuVSLAM 병진 속도를 EKF 에 넣는가?
- 궤도가 제자리 회전 중 옆으로 밀리는데 휠 · 자이로로는 보이지 않는다. 라이다 스캔 정합(rf2o)은 사람이 시야를 크게 가리면 오차가 커져 기각, 카메라 영상 오도메트리(cuVSLAM)의 병진 속도(vx · vy)만 넣는다(위치는 SLAM 이 맡음). 순회 한 번(444 s) 동안 SLAM 위치와의 최대 차이 휠만 4.81 m → EKF 0.36 m. → [`Docs/stack/fusion.md`](./Docs/stack/fusion.md)

### 7.6 왜 Smac Hybrid-A* 인가? (NavFn 에서 바꿈)
- NavFn 은 경로 한 점에서 장애물까지 거리로 비용을 매겨 차체를 내접원으로 본다 → 직사각형 모서리가 상자에 붙는 경로가 나왔다. 차체 모양으로 충돌을 검사하는 Smac Hybrid-A* 로 바꿔 상자 옆 최소 간격 3.1 → 10.8 cm. Smac 이 실패하면 NavFn 으로 대체(BT `PlanSmacOrNavFn`). → [`Docs/stack/navigation.md`](./Docs/stack/navigation.md)

---

## 8. 진행 경과

| 시기 | 한 일 | 기록 |
|---|---|---|
| 2026-08-26 ~ 27 | 1:90 BLDC 모터 교체, 트랙 게이지 실측, 보드 자이로 무반응 → 카메라 IMU | `Docs/debug_log/2026-08-26` · `2026-08-27` |
| 08-28 ~ 09-02 | SLAM 첫 지도, EKF · Nav2 도입 | `2026-08-28` ~ `2026-09-02` |
| 09-03 ~ 09-09 | 스톨 판정 재설계, PWM 20 kHz 정정, micro-ROS 보드율 회귀 우회 | `2026-09-03` · `2026-09-07` · `2026-09-09` |
| 09-18 ~ 09-21 | 센서 데크 yaw 보정, MPPI · STVL 기준선 | `2026-09-18` · `2026-09-21/BASELINE_STVL.md` |
| 09-21 ~ 09-23 | Isaac ROS nvblox 로 이전 | `Docs/05_nvblox/PHASE_N_RESULTS.md` |
| 09-28 ~ 10-23 | slam_toolbox 회전 처리 포크, 사무실 지도(office_v3), rf2o 시험 · 기각, cuVSLAM 병진 속도 융합 | `Docs/issues/` 해당 카드 |
| 10-12 ~ 10-22 | DDS 포화 해소, 유령 칸 · 깊이 프리셋 | 같음 |
| 10-27 ~ 11-11 | Smac Hybrid-A* 채택, 순회 기준선 3 회(f2tt1 · f2tt2 · f2rr1) | `TEST_COURSE_AND_GATES.md` |

---

## 9. 하드웨어가 바뀌어도 유지하는 것
- micro-ROS 토픽 이름 · 메시지 의미(§5.3)
- FreeRTOS 태스크 구조, App 층 로직(속도 제어 · 오도메트리 · 안전)
- HAL 인터페이스(`i_motor_driver` · `i_encoder` 등) — 바뀌는 것은 Driver · Comm 층
- Jetson 쪽 ROS 2 구성(센서 · 융합 · 계획) — 차체 치수 · 센서 위치는 URDF 만 고친다

---

## 10. 미해결 사항

### 10.1 확인되지 않은 것
- [ ] 모터 내장 드라이버의 과전류 보호 사양
- [ ] 배터리 셀 화학 · 용량 · 방전 차단 전압
- [ ] 보드 ICM-20948 자이로 무반응 원인
- [ ] micro-ROS 2 Mbps 회귀 원인(배선 · PWM 20 kHz · CH340 드라이버 후보) → [`microros-baud-regression`](./Docs/issues/microros-baud-regression.md)
- [ ] 정지 중 odom 방향 드리프트(분당 0.04 ~ 0.39°) 원인 → [`stationary-yaw-drift`](./Docs/issues/stationary-yaw-drift.md)
- [x] 라이다 모델 = RPLidar S2L, 카메라 = RealSense D455f
- [x] 트랙 게이지 0.245 m 실측, 유효 게이지 0.443 m

### 10.2 동작상 남은 문제
- [ ] 좁은 통로 안에서 벽에 붙어 회전해 나올 때 Smac 이 경로를 못 찾는 경우(NavFn 대체로 빠져나옴, 통로가 더 좁아지면 정지) → [`smac-hybrid-adoption`](./Docs/issues/smac-hybrid-adoption.md)
- [ ] 펌웨어 micro-ROS 세션 재수립 없음(agent 재기동 시 보드 리셋 필요)

---

## 11. 개발 도구 · 환경

### 11.1 펌웨어
- STM32CubeMX(핀맵 · 클럭 · FreeRTOS 생성), arm-none-eabi-gcc · Makefile, ST-Link V2/V3, FreeRTOS(CMSIS-RTOS v2), `micro_ros_stm32cubemx_utils`.

### 11.2 Jetson
- Ubuntu 22.04 · JetPack 6 · ROS 2 Humble · colcon. C++(Nav2 플러그인 · 성능 노드), Python(launch · 유틸 · 분석).
- 검증은 실물 주행 + rosbag 재생 · 오프라인 분석으로 한다(시뮬레이터는 쓰지 않음). 운용 도구 목록 → [`Docs/tools/README.md`](./Docs/tools/README.md)

---

## 12. 참고 자료
- ROS REP-103(좌표 · 단위): https://www.ros.org/reps/rep-0103.html
- ROS 2 Humble: https://docs.ros.org/en/humble/ · Nav2: https://docs.nav2.org/ · micro-ROS: https://micro.ros.org/
- Isaac ROS: https://nvidia-isaac-ros.github.io/
- 데이터시트: STM32F405RGT6(DS8626, ST), ICM-20948(TDK InvenSense), RM3100(PNI Sensor)

---

## 13. 변경 이력

| 버전 | 날짜 | 변경 내용 |
|---|---|---|
| 1.0 ~ 1.4 | 2026-05-14 ~ 09-01 | 초기 계획 문서(MCU · 통신 방식 결정, 계획 단계). 원문은 git 이력(커밋 `4188b088` 까지의 판) |
| 2.0 | 2026-12-02 | 지금 구성 문서로 다시 씀: 계획 절(제품 정의 · 단계 계획 · 로드맵 · 이식 계획 · 작업 지침) 삭제, 옛 값 정정(통신 921 600 → 460 800 bps, 휠 둘레 · 토픽 주기 · 센서 모델 · 스톨 판정 · 배터리), 주요 설계 결정(nvblox · cuVSLAM · Smac)과 진행 경과 추가 |

---

*문서 끝.*
