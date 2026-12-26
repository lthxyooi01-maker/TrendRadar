# C5 公共热点雷达配置说明

本仓库是 `sansan0/TrendRadar` 的个人 Fork，用于北美 TikTok 影视解说账号的 C5 补充雷达。

## 目标

- 广收美国、加拿大、全球公共议程以及中国主流热榜，不提前限定为影视关键词。
- AI 只做第一轮初筛：公共注意力、北美受众相关性、影视桥接、时效与可执行性。
- 每批最多保留 3 条；没有合格候选时静默，不发邮件。
- 命中后把标题与来源交给 `$选题` 做事实核验、受众需求判断、路径分流和 A/B 归位。

## 当前数据层

- 中国热榜：头条、百度、华尔街见闻、澎湃、B 站、微博、抖音、知乎。
- 北美/全球公共议程：Google News US Top、World、Business、Technology、Entertainment、Sports，以及 Canada Top。
- 搜索趋势：Google Trends US / Canada。
- 影视行业补充：Variety、Deadline、The Hollywood Reporter、IndieWire。

TrendRadar 当前不直接读取 TikTok 站内榜或 X 站内趋势；这两类平台原生信号后续应作为独立补充源，不能把新闻热榜冒充站内传播验证。

## GitHub Actions

- Workflow：`.github/workflows/crawler.yml`
- 频率：每 6 小时一次（UTC `17 */6 * * *`），也可在 Actions 页面手动触发。
- 状态持久化：通过 `actions/cache` 保存 `output/`，避免 runner 销毁后丢失当日 SQLite 与增量状态。
- 采集端不保存大模型密钥：Actions 只抓取原始热榜与 RSS，导出 `output/c5/latest.json`，并上传名为 `c5-radar` 的 Artifact（保留 14 天）。
- 云端 AI 推送默认留空；AI 初筛由本机 Codex 的「C5 热点雷达」专用窗口完成，避免把本机 `127.0.0.1` 网关或密钥暴露给 GitHub。

## 本地桥接

专用窗口的运行脚本位于：

- `C:\Users\lin\Documents\Codex\2026-12-26\c5\radar\run_once.py`
- 每次读取最新成功的 `Get Hot News` Artifact，调用本机 OpenAI 兼容网关 `http://127.0.0.1:3065/v1`，使用 C5 画像初筛。
- 最多输出 3 条；候选必须通过标题、来源、原文证据校验；无候选时返回 `no_candidates`。
- 密钥以当前 Windows 用户的 DPAPI 密文保存，不写入仓库、配置、README 或提交记录。

不要把任何密钥写进 `config.yaml`、README、提交记录或聊天截图。GitHub Actions runner 无法访问本机 `127.0.0.1` 网关，因此不要把该地址配置成 Actions 的 `AI_API_BASE`。

## 本地检查

```powershell
uv sync --frozen --no-dev
uv run python -m trendradar --help
uv run python scripts/export_c5_candidates.py --output output/c5/latest.json
```

本地采集不需要 `AI_API_KEY`；AI 初筛由专用窗口的 `run_once.py` 完成。
