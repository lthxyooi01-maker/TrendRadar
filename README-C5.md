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
- 模式：`report.mode: incremental`，只处理新增内容；无匹配不发信。
- 推送上限：`ai_filter.max_push_items: 3`，按相关度分数对热榜与 RSS 统一截断。

## GitHub Secrets

请在 Fork 仓库的 `Settings → Secrets and variables → Actions` 配置：

| Secret | 说明 |
|---|---|
| `AI_API_KEY` | 大模型 API Key |
| `AI_MODEL` | LiteLLM 模型名，默认建议 `deepseek/deepseek-flash` |
| `AI_API_BASE` | 仅在自定义 OpenAI 兼容网关时需要 |
| `EMAIL_FROM` | `lthxyooi01@gmail.com` |
| `EMAIL_PASSWORD` | Gmail App Password（16 位应用专用密码，不是 Google 账号密码） |
| `EMAIL_TO` | `lthxyooi01@gmail.com` |
| `EMAIL_SMTP_SERVER` | `smtp.gmail.com` |
| `EMAIL_SMTP_PORT` | `587` |

不要把任何密钥写进 `config.yaml`、README、提交记录或聊天截图。

## 本地检查

```powershell
uv sync --frozen --no-dev
uv run python -m trendradar --help
```

本地运行会读取环境变量；没有 `AI_API_KEY` 时不要期待 AI 筛选成功。
