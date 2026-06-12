#!/usr/bin/env python3
"""泊松进球模型：用市场赔率反推期望进球数，输出全套比分/半场/点球概率。

用法：
  # 由 1X2 欧赔 + 大小球赔率拟合（推荐）
  python3 poisson_model.py --odds 主胜 平 客胜 --ou 大球赔率 小球赔率 [--line 2.5] [--knockout]

  # 直接指定期望进球
  python3 poisson_model.py --lambdas 主队λ 客队λ [--knockout]

示例：
  python3 poisson_model.py --odds 1.80 3.50 4.55 --ou 2.25 1.69
"""
import argparse
import json
import math
import sys

MAX_GOALS = 10          # 截断上限，10 球外概率可忽略
FIRST_HALF_SHARE = 0.42  # 历史规律：上半场约占总进球 42%


def pois(k: int, lam: float) -> float:
    return lam ** k * math.exp(-lam) / math.factorial(k)


def demargin(odds: list) -> list:
    """去抽水：隐含概率归一化。"""
    raw = [1.0 / o for o in odds]
    s = sum(raw)
    return [p / s for p in raw]


def outcome_probs(lh: float, la: float):
    """主胜/平/客胜概率。"""
    win = draw = lose = 0.0
    for i in range(MAX_GOALS + 1):
        for j in range(MAX_GOALS + 1):
            p = pois(i, lh) * pois(j, la)
            if i > j:
                win += p
            elif i == j:
                draw += p
            else:
                lose += p
    return win, draw, lose


def total_under_prob(lh: float, la: float, line: float) -> float:
    """总进球 < line 的概率（line 取 2.5 即 P(总进球<=2)）。"""
    lam = lh + la
    return sum(pois(k, lam) for k in range(int(line) + 1))


def fit_lambdas(p_win: float, p_draw: float, p_under: float, line: float):
    """网格搜索拟合 λ主/λ客，匹配市场的胜/平概率和大小球概率。"""
    best, best_err = (1.3, 1.1), float("inf")
    lam = 0.2
    grid = [0.2 + 0.02 * i for i in range(190)]  # 0.2 ~ 4.0
    for lh in grid:
        for la in grid:
            if lh + la > 6.0:
                continue
            w, d, _ = outcome_probs(lh, la)
            u = total_under_prob(lh, la, line)
            err = (w - p_win) ** 2 + (d - p_draw) ** 2 + (u - p_under) ** 2
            if err < best_err:
                best_err, best = err, (lh, la)
    return best


def top_scores(lh: float, la: float, n: int = 6):
    scores = []
    for i in range(6):
        for j in range(6):
            scores.append(((i, j), pois(i, lh) * pois(j, la)))
    scores.sort(key=lambda x: -x[1])
    return scores[:n]


def shootout(p_gk_edge: float = 0.0):
    """点球大战基准 50/50，可输入门将/历史修正值（如 +0.05）。"""
    return 0.5 + p_gk_edge


def analyze(lh: float, la: float, knockout: bool):
    w, d, l = outcome_probs(lh, la)
    result = {
        "lambdas": {"home": round(lh, 2), "away": round(la, 2),
                    "total": round(lh + la, 2)},
        "full_time": {"home_win": round(w, 3), "draw": round(d, 3),
                      "away_win": round(l, 3)},
        "top_scores": [
            {"score": f"{i}-{j}", "prob": round(p, 3)}
            for (i, j), p in top_scores(lh, la)
        ],
    }
    # 半场拆分
    for name, share in (("first_half", FIRST_HALF_SHARE),
                        ("second_half", 1 - FIRST_HALF_SHARE)):
        hw, hd, hl = outcome_probs(lh * share, la * share)
        hs = top_scores(lh * share, la * share, 3)
        result[name] = {
            "home_win": round(hw, 3), "draw": round(hd, 3),
            "away_win": round(hl, 3),
            "top_scores": [
                {"score": f"{i}-{j}", "prob": round(p, 3)} for (i, j), p in hs
            ],
        }
    # 推荐四件套（各取最大概率项）
    ft = result["full_time"]
    pick = max(ft, key=ft.get)
    result["recommendation"] = {
        "full_time": pick,
        "first_half": max(result["first_half"],
                          key=lambda k: result["first_half"][k]
                          if k != "top_scores" else -1),
        "second_half": max(result["second_half"],
                           key=lambda k: result["second_half"][k]
                           if k != "top_scores" else -1),
        "score_main": result["top_scores"][0]["score"],
        "score_backup": result["top_scores"][1]["score"],
    }
    if knockout:
        # 加时按 30/90 缩放再乘 0.9（加时进球率略低）
        et_lh, et_la = lh / 3 * 0.9, la / 3 * 0.9
        ew, ed, el = outcome_probs(et_lh, et_la)
        result["knockout"] = {
            "p_extra_time": round(d, 3),
            "extra_time": {"home_win": round(ew, 3), "draw": round(ed, 3),
                           "away_win": round(el, 3)},
            "p_penalties_overall": round(d * ed, 3),
            "penalties_note": "点球基准 50/50，按门将扑点/历史/罚手可用性手动修正 ±5~10%",
        }
    return result


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--odds", nargs=3, type=float,
                    metavar=("HOME", "DRAW", "AWAY"), help="1X2 欧赔")
    ap.add_argument("--ou", nargs=2, type=float, metavar=("OVER", "UNDER"),
                    help="大球/小球欧赔")
    ap.add_argument("--line", type=float, default=2.5, help="大小球盘口线")
    ap.add_argument("--lambdas", nargs=2, type=float,
                    metavar=("HOME", "AWAY"), help="直接指定期望进球")
    ap.add_argument("--knockout", action="store_true", help="淘汰赛模式")
    args = ap.parse_args()

    if args.lambdas:
        lh, la = args.lambdas
        meta = {"mode": "direct_lambdas"}
    elif args.odds:
        pw, pd, pl = demargin(args.odds)
        if args.ou:
            po, pu = demargin(args.ou)
        else:
            pu = 0.55  # 无大小球数据时假设小球略占优
        lh, la = fit_lambdas(pw, pd, pu, args.line)
        meta = {"mode": "fit_from_odds",
                "market_probs": {"home": round(pw, 3), "draw": round(pd, 3),
                                 "away": round(pl, 3),
                                 "under": round(pu, 3)}}
    else:
        ap.print_help()
        sys.exit(1)

    out = {"input": meta, **analyze(lh, la, args.knockout)}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
