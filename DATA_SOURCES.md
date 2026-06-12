# 数据源与核验规范

## 赛前锁定提醒

做预测时，搜索结果里若混入实时比分、场上事件或最终赛果（比赛已开球的情况），**只能用于确认开球时间和首发，禁止作为预测输入**，并在输出中声明已忽略。赛果数据仅在"赛后对照/复盘"任务中允许使用。

## 来源优先级

```
用户提供数据 > FIFA 官方 > 各国足协/球队官方 > 权威体育媒体（ESPN/BBC/The Athletic）> 数据平台（FBref/WhoScored/Transfermarkt）> 模型已有知识（仅限历史数据，须标注）
```

## 必须联网核验的信息

- 最新比分与赛果、实时积分榜
- 首发阵容与替补（开赛前约 1 小时官方公布，之前只能标"预计首发"）
- 伤病/停赛名单
- 赛程与场地
- 盘口赔率
- FIFA 最新排名

## 推荐搜索关键词

| 信息 | 搜索词（替换队名/日期） |
|------|------------------------|
| 赛程赛果 | `World Cup 2026 TeamA vs TeamB result` / `世界杯 赛程 积分榜` |
| 伤停 | `TeamA injury news World Cup` / `TeamA squad injury update` |
| 首发 | `TeamA vs TeamB lineups confirmed` |
| 赔率 | `TeamA vs TeamB odds`（1X2 + over/under 2.5）|
| 半场倾向 | `TeamA first half goals stats` / `TeamA half time full time record` |
| FIFA 排名 | `FIFA world ranking latest` |
| 历史交锋 | `TeamA vs TeamB head to head record` |
| 门将扑点 | `GoalkeeperName penalty save record` |
| 点球历史 | `TeamA penalty shootout history World Cup` |

## 可使用已有知识（须标注"根据历史数据"）

- 历史交锋、历届世界杯战绩
- 球队传统战术风格、教练执教理念
- FIFA 通用规则

## 冲突处理

- 多源不一致 → 官方来源优先，并明确列出冲突："A 来源称 X，B 来源称 Y"
- 仅单一媒体报道且未获官方确认 → 标 📰，依赖该信息的结论降一级信心
- 找不到可靠来源 → 标 ⚠️ 未确认，或直接写"信息不足"

## 引用格式

```
【来源：FIFA.com，截至 2026-07-10】
【来源：ESPN 报道，2026-07-09，📰 媒体报道】
【来源：球队官方公告，✅ 官方确认】
【来源：用户提供，👤】
```

## 禁止行为

- 编造比分、首发、伤病名单、赔率
- 把模型推测伪装成官方消息
- 引用不存在的报道
