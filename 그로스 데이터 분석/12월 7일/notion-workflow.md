**English** | [한국어](notion-workflow.ko.md)

# 📒 Notion Lecture-Notes Workflow & Daily Automation

This workflow turns each lecture into a **review note → GitHub → Notion**. Every morning it also **creates a date-and-weather page automatically**.

## 1. Overall flow

```
Lecture PDF ─▶ Review note (Markdown) ─▶ GitHub repo (version control, portfolio)
                                     └▶ Notion page (daily review)
Every day 09:00 ─▶ Fetch Seoul weather ─▶ Create a Notion page like "12월 8일 (화) · 날씨 맑음"
```

💡 **In plain words:** GitHub keeps the source notes safe; Notion is the daily study space. The date page appears on its own every morning.

## 2. Notion structure

```
Personal workspace
└ 📘 그로스 분석 강의노트 (Growth Analytics Lecture Notes)
   └ 🌧️ 12월 7일 (월) · 날씨 비옴          ← daily date page (auto-created)
      └ 🧹 12/07 Data preprocessing & statistics basics  ← that day's review note
```

Each date page holds:
- **Seoul weather**: condition, min/max temperature, chance of rain
- **📚 What I learned today**: that day's lecture note as a subpage
- **✍️ One-line reflection**

💡 **In plain words:** lecture notes sit in date folders, so "what did I learn that day?" is one click away.

## 3. Daily automation (scheduled task)

| Item | Detail |
|---|---|
| Schedule | Every day at 09:00 (cron `0 9 * * *`) |
| Weather data | [Open-Meteo](https://open-meteo.com/) free API, Seoul (37.57, 126.98) |
| Destination | Under the Notion page `그로스 분석 강의노트` |
| Title format | `{month}월 {day}일 ({weekday}) · 날씨 {condition}` |
| Runs on | Claude scheduled task + Notion connector |

**Safeguards**
1. It checks the connected Notion **workspace ID** first and creates nothing if it is the wrong workspace.
2. If a page for today already exists, it **does not create a duplicate**.
3. If the weather call fails, it writes "확인 불가" (unavailable) and still creates the page.

**Weather code → Korean label (WMO codes)**

| Code | Label | Emoji |
|---|---|---|
| 0 | 맑음 (clear) | ☀️ |
| 1, 2 | 구름 조금 (partly cloudy) | 🌤️ |
| 3 | 흐림 (overcast) | ☁️ |
| 45, 48 | 안개 (fog) | 🌫️ |
| 51–67 | 비옴 (rain) | 🌧️ |
| 71–77, 85, 86 | 눈옴 (snow) | 🌨️ |
| 80–82 | 소나기 (showers) | 🌦️ |
| 95–99 | 천둥번개 (thunderstorm) | ⛈️ |

💡 **In plain words:** like a morning alarm, Claude checks the weather and prepares the day's note page, with checks so it never doubles up or writes to the wrong place.

## 4. Problems solved along the way

| Problem | Cause | Fix |
|---|---|---|
| Notion connector missing in the session | Connector was not connected for the Claude team org | Reconnected Notion under that org |
| Pages landed in the wrong workspace | A connector is bound to **one** workspace | Reconnected to the intended workspace (personal workspace) |
| Could not move pages across workspaces | Notion allows **copy only** between workspaces | Copied the page tree with all subpages |
| Workspace-name check almost failed | Notion returns a curly apostrophe (`’`) in the name | Compare by **workspace ID** instead |

🎤 **Interview line:** "I automated my daily note setup with a scheduled job, pulled in external API data, and designed safeguards such as duplicate prevention and target verification."
