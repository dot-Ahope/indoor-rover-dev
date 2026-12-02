#!/usr/bin/env python3
"""lib_scene_clean — fig_scene.py --style clean · paper 의 그리기 부분(직접 실행하지 않음, import 전용). (2026-12-02 §4 · §5)
  왜: 사용자 — README 대문의 '실제 촬영 + 장면' 영상에서 "옆에 시각화 툴이 일관성이 없고 구리다", "주행은 영상으로 프레임 좀 나오게".
      그때까지 두 영상의 오른쪽 판은 RViz 흉내(어두운 바탕 · 원색 색표, fig_rviz_video)와 matplotlib 축 그래프(fig_scene 스타일 D)로 달랐다.
      → 두 주행을 같은 그리기로(§4 clean). 이어서 사용자 "학술지 톤으로 시각화 하는 것은 어떠한가?" → 비교 시안(§5 paper).
  로버 움직임: 없음. 인자: 없음(모듈) — fig_scene.py 가 읽은 데이터(D · EV · BLK · PL)를 받아 그림.
  그리는 자료(두 스타일 공통, 뜻은 fig_scene 의 다른 스타일과 같음):
    전역 코스트맵, 깊이 카메라 = nvblox 거리 지도(/nvblox_node/static_map_slice)의 장애물 칸(값 ≤ 0) 중 지금 시야(±43° · 0.3 ~ 2.0 m) 안,
    라이다, 전역 경로 = BT 경로(lib_rover.bt_plans, 바뀐 뒤 3 s 는 직전 경로 점선), 지나온 길, 차체(+ 앞 표시). MPPI 궤적은 저속이라 차체 밑에 가려 안 그림.
  clean(§4): 축 · 눈금 없음, 창 중심이 로버를 지수 평활로 따라감, 위 글 상자(주행 · 시각 · 배속) · 사건 상자, 아래 범례 띠 · 1 m 눈금자.
  paper(§5): 학술지 그림 형식 — 창 고정(구간 전체 궤적을 감싸는 정사각), 축 x · y (m) 와 1 m 눈금, 세리프 글꼴(Times New Roman · STIX),
    Okabe–Ito 색(색맹 안전), 회색조 코스트맵, 틀 있는 범례, 판 이름 '(b) …', 시각은 t = … s(구간 시작 기준), 사건은 기울임 글자 한 줄(색 상자 없음).
  --still HH:MM:SS[,…] 이면 영상 대신 그 시각들의 PNG(출력 이름_HHMMSS.png)."""
import math
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.lines import Line2D
import lib_rover as L

# 사건 이름(lib_rover.EVENTS 의 이름) → 보일 짧은 말. 여기 없는 사건은 표시 안 함.
SHOW = {'PathBlockedAhead': 'path blocked ahead -> replan', 'blocked 2 s -> stop': 'path blocked -> stop',
        'MonotoneEscape': 'escape maneuver', 'new global plan': 'new global plan', 'goal reached': 'goal reached',
        'Smac failed -> NavFn': 'Smac failed -> NavFn fallback'}


def _pose(D, t):
    Tmo = L.last(D['mo'], t)[1]; return Tmo, Tmo @ L.last(D['ob'], t)[1]


def _layers(ax, D, PL, S, CM, tf, st, k):
    """자료 층을 ax 에 그림. st = 경로 바뀜 상태 dict(prev · cur · chg), k = 크기 배율 dict."""
    Tmo, T = _pose(D, tf); x, y, yaw = L.xyyaw(T)
    g = L.last(D['glo'], tf)
    if g: ax.imshow(L.cm_index(g[4]), cmap=CM, vmin=0, vmax=101, origin='lower', interpolation='nearest', extent=L.grid_extent(g), zorder=0)
    cx, cy = x + L.CAMX * math.cos(yaw), y + L.CAMX * math.sin(yaw)
    sl = L.last(D['slice'], tf)
    if sl is not None:
        _, sfr, sox, soy, sres, sunk, SG = sl
        ii, jj = np.nonzero((SG <= 0.0) & (SG != sunk))
        if len(ii):
            Q = np.c_[sox + (jj + 0.5) * sres, soy + (ii + 0.5) * sres]
            if sfr != 'map': Q = L.w2(Tmo, Q)
            dx, dy = Q[:, 0] - cx, Q[:, 1] - cy; r = np.hypot(dx, dy)
            br = np.abs((np.arctan2(dy, dx) - yaw + math.pi) % (2 * math.pi) - math.pi)
            Q = Q[(br <= L.HFOV) & (r <= 2.0) & (r >= 0.3)]
            if len(Q): ax.scatter(Q[:, 0], Q[:, 1], s=k['depth'], c=S['local'], marker=k.get('dmk', 'o'), alpha=0.85, linewidths=0, zorder=4)
    sc = L.last(D['scan'], tf)
    if sc and tf - sc[0] < 0.5:
        Tl = L.chain(D['static'], sc[1])
        if Tl is not None:
            SP = L.w2(T @ Tl, sc[2]); ax.scatter(SP[:, 0], SP[:, 1], s=k['scan'], c=S['scan'], linewidths=0, zorder=5)
    p = L.last([q for q in PL if q[0] <= tf], tf)
    if p is not None and (st['cur'] is None or p[0] != st['cur'][0]):
        if st['cur'] is not None: st['prev'], st['chg'] = st['cur'], tf
        st['cur'] = p
    if st['prev'] is not None and tf - st['chg'] < 3.0:
        P = st['prev'][1]; ax.plot(P[:, 0], P[:, 1], color=k['prevc'], lw=k['prev'], ls=(0, (4, 3)), alpha=k.get('preva', 1.0), zorder=3)
    if st['cur'] is not None:
        P = st['cur'][1]; ax.plot(P[:, 0], P[:, 1], color=S['plan'], lw=k['plan'], zorder=3, solid_capstyle='round')
    if 'xy' not in st: st['xy'] = np.array([L.xyyaw(_pose(D, t)[1])[:2] for t in st['ts']]).reshape(-1, 2); st['tt'] = np.array(st['ts'])
    tr_ = st['xy'][st['tt'] <= tf]
    if len(tr_): ax.plot(tr_[:, 0], tr_[:, 1], color=S['trail'], lw=k['trail'], zorder=3, solid_capstyle='round')
    ax.add_patch(Polygon(L.w2(T, L.FP), closed=True, fc=k['bodyfc'], ec=k['bodyec'], lw=k['bodylw'], alpha=k['bodya'], zorder=8))
    ax.add_patch(Polygon(L.w2(T, [[0.22, 0], [0.12, 0.07], [0.12, -0.07]]), closed=True, fc=k['nose'], ec='none', zorder=9))
    return x, y


def _times(A, D):
    ts = [t for t in np.arange(D['tA'], D['tB'], A.speed / A.fps) if L.last(D['ob'], t) is not None and D['mo']]
    if not A.still: return ts, ts
    want = [L.hms_epoch(D['day'], h) for h in A.still.split(',')]
    return ts, want


def render(A, D, EV, BLK, PL, S, CM, RUN):
    (_paper if A.style == 'paper' else _clean)(A, D, EV, PL, S, CM, RUN)


def _out(A, fig, frames, draw):
    """영상이면 frames 전부를 writer 로, --still 이면 frames(요청 시각)마다 PNG."""
    if A.still:
        base = Path(A.out); n = 0
        for tf in frames:
            draw(tf); f = base.with_name(f'{base.stem}_{L.hms(tf).replace(":", "")}.png'); fig.savefig(f, dpi=100, facecolor=fig.get_facecolor()); n += 1
            print('->', f)
        return n
    w = L.writer(A.out, A.fps)
    if hasattr(w, 'bitrate'): w.bitrate = 9000
    with w.saving(fig, A.out, 100):
        for tf in frames: draw(tf); w.grab_frame()
    print('->', A.out); return len(frames)


def _clean(A, D, EV, PL, S, CM, RUN):
    px = A.px; fig = plt.figure(figsize=(px / 100, px / 100), dpi=100, facecolor=S['bg'])
    foot = 0.13                                             # 아래 범례 띠 높이(그림 비율)
    ax = fig.add_axes([0, foot, 1, 1 - foot]); fx = fig.add_axes([0, 0, 1, foot]); fx.axis('off')
    fs = px / 1080 * 1.45                                    # 글자 · 선 배율(README 폭에서 판이 약 450 px 로 줄어 1.45 배 — §4 둘째 렌더)
    # 범례 순서 = 계열끼리 한 열(ncol=3 은 열 우선): 움직임(파랑) | 센서(따뜻한 색) | 지도(회색) — 12-02 §6
    items = [('line', S['plan'], 'global plan'), ('line', S['trail'], 'path driven'),
             ('dot', S['scan'], 'lidar'), ('sqs', S['local'], 'depth camera'), ('sq', '#343a40', 'obstacle (costmap)')]
    hs = [Line2D([], [], color=c, lw=2.4 * fs, label=l) if t == 'line' else
          Line2D([], [], color=c, marker='o' if t == 'dot' else 's', ms={'dot': 5, 'sqs': 6, 'sq': 7}[t] * fs, ls='', label=l) for t, c, l in items]
    fx.legend(handles=hs, loc='center', ncol=3, frameon=False, fontsize=11 * fs, handlelength=1.6, columnspacing=1.0, labelcolor='#495057')
    fx.axhline(1.0, color='#e9ecef', lw=1)
    ts, frames = _times(A, D)
    k = dict(depth=(14 * fs) ** 2 * 0.25, dmk='s', scan=(9 * fs) ** 2 * 0.25, prev=2.0 * fs, prevc=S['plan'], preva=0.85, plan=3.2 * fs, trail=2.6 * fs,
             bodyfc='white', bodyec='#343a40', bodylw=2.6 * fs, bodya=1.0, nose='#343a40')   # 12-02 사용자: 흰 사각형 + 장애물과 같은 색 테두리(색 수 줄임)
    st = dict(prev=None, cur=None, chg=-99.0, ts=ts, c=None)
    a = 1 - math.exp(-A.speed / A.fps / 1.2)                 # 창 중심 평활(시정수 1.2 s, 기록 시간 기준)

    def draw(tf):
        ax.clear(); ax.set_facecolor(S['bg']); ax.set_aspect('equal'); ax.axis('off')
        x, y = _layers(ax, D, PL, S, CM, tf, st, k)
        if st['c'] is None or A.still: st['c'] = (x, y)
        else: st['c'] = (st['c'][0] + a * (x - st['c'][0]), st['c'][1] + a * (y - st['c'][1]))
        cxs, cys = st['c']; vy = A.view * (1 - foot)
        ax.set_xlim(cxs - A.view, cxs + A.view); ax.set_ylim(cys - vy, cys + vy)
        x1 = cxs + A.view * 0.88; y1 = cys - vy * 0.90
        ax.plot([x1 - 1.0, x1], [y1, y1], color='#495057', lw=2.4 * fs, zorder=10, solid_capstyle='butt')
        ax.text(x1 - 0.5, y1 + A.view * 0.025, '1 m', ha='center', va='bottom', fontsize=12 * fs, color='#495057', zorder=10,
                bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.85))
        ax.text(0.025, 0.975, f'{RUN}   {L.hms(tf)}   x{A.speed:g}', transform=ax.transAxes, ha='left', va='top', fontsize=13 * fs,
                color='#343a40', zorder=11, bbox=dict(boxstyle='round,pad=0.35', fc='white', ec='#dee2e6', alpha=0.92))
        e = max((e for e in EV if e[0] <= tf and tf - e[0] < 2.5 and e[1] in SHOW), key=lambda e: e[0], default=None)
        if e:
            ax.text(0.975, 0.975, SHOW[e[1]], transform=ax.transAxes, ha='right', va='top', fontsize=13 * fs, color='white', zorder=11,
                    bbox=dict(boxstyle='round,pad=0.35', fc=S['ev'], ec='none', alpha=0.92))
    print('frames', _out(A, fig, frames, draw))


def _paper(A, D, EV, PL, S, CM, RUN):
    plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Times New Roman', 'DejaVu Serif'], 'mathtext.fontset': 'stix',
                         'axes.linewidth': 0.8, 'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.top': True, 'ytick.right': True})
    px = A.px; fig = plt.figure(figsize=(px / 100, px / 100), dpi=100, facecolor='white')
    fs = px / 1080 * 1.45
    ax = fig.add_axes([0.14, 0.12, 0.82, 0.80])
    ts, frames = _times(A, D)
    # 고정 창: 구간 전체 궤적을 감싸고 0.8 m 여유, 정사각
    P = np.array([L.xyyaw(_pose(D, t)[1])[:2] for t in ts]); c = (P.min(0) + P.max(0)) / 2
    h = max(*(P.max(0) - P.min(0))) / 2 + 0.8
    k = dict(depth=(11 * fs) ** 2 * 0.25, scan=(7 * fs) ** 2 * 0.25, prev=1.2 * fs, prevc='#555555', plan=2.0 * fs, trail=1.6 * fs,
             bodyfc='#cfe3f3', bodyec=S['body'], bodylw=1.4 * fs, bodya=1.0, nose=S['body'])
    st = dict(prev=None, cur=None, chg=-99.0, ts=ts)
    hs = [Line2D([], [], color=S['plan'], lw=2.0 * fs, label='Global plan'), Line2D([], [], color='#555555', lw=1.2 * fs, ls=(0, (4, 3)), label='Previous plan'),
          Line2D([], [], color=S['trail'], lw=1.6 * fs, label='Driven path'), Line2D([], [], color=S['scan'], marker='o', ms=3.5 * fs, ls='', label='LiDAR'),
          Line2D([], [], color=S['local'], marker='o', ms=4 * fs, ls='', label='Depth camera'),
          Line2D([], [], color='#6e6e6e', marker='s', ms=5.5 * fs, ls='', label='Lethal cost')]
    t0 = D['tA']

    def draw(tf):
        ax.clear(); ax.set_aspect('equal')
        _layers(ax, D, PL, S, CM, tf, st, k)
        ax.set_xlim(c[0] - h, c[0] + h); ax.set_ylim(c[1] - h, c[1] + h)
        ax.xaxis.set_major_locator(plt.MultipleLocator(1.0)); ax.yaxis.set_major_locator(plt.MultipleLocator(1.0))
        ax.tick_params(labelsize=11 * fs, length=4 * fs, width=0.8)
        ax.set_xlabel('$x$ (m)', fontsize=12 * fs); ax.set_ylabel('$y$ (m)', fontsize=12 * fs)
        ax.legend(handles=hs, loc='upper left', fontsize=9 * fs, frameon=True, fancybox=False, edgecolor='black', framealpha=0.95,
                  handlelength=1.6, borderpad=0.4, labelspacing=0.3).get_frame().set_linewidth(0.6)
        fig.texts.clear()
        fig.text(0.14, 0.955, f'(b) Map frame — run {RUN}', fontsize=12.5 * fs, ha='left', va='center')
        e = max((e for e in EV if e[0] <= tf and tf - e[0] < 2.5 and e[1] in SHOW), key=lambda e: e[0], default=None)
        fig.text(0.96, 0.955, f'$t$ = {tf - t0:5.1f} s' + (f'   —   {SHOW[e[1]]}' if e else ''), fontsize=11 * fs, ha='right', va='center',
                 style='italic' if e else 'normal')
    print('frames', _out(A, fig, frames, draw))
