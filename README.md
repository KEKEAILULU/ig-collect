# GitHub Actions 免费采集 · 操作步骤

> 零成本：public 仓库的 Actions 分钟数免费无限。不需要服务器、不需要信用卡。
> ⚠ 风险如实说：Actions 是机房共享 IP，Instagram 可能 challenge 小号。备 3-5 个小号。

## 1. 建仓库
GitHub 页面已打开（github.com/new）：
- Repository name：`ig-collect`（随意）
- 选 **Public**（免费无限 Actions 分钟）
- 不要勾选 README / .gitignore（保持空仓库）

## 2. 本地上传文件（PowerShell）

```powershell
cd C:\Users\Administrator\Desktop\instagram\gh-actions
git init
git add .
git commit -m "init"
git branch -M main
git remote add origin https://github.com/<你的用户名>/ig-collect.git
git push -u origin main
```

（首次 push 会弹浏览器登录 GitHub 授权。）

## 3. 加 Secrets（仓库页面 → Settings → Secrets and variables → Actions）

| Secret | 值 |
|---|---|
| `IG_USERNAME` | 你的 Instagram 小号用户名 |
| `IG_PASSWORD` | 小号密码（只在首次登录用） |

## 4. 首次登录生成 session

仓库页面 → Actions → `ig-collect` → Run workflow → mode 填 **login** → 运行。

- 成功后在该次运行的 Artifacts 里下载 `session` 文件（保留 1 天）。
- 如果失败（challenge_required / 401）：换个小号或隔天再试。

## 5. 把 session 存成 secret

PowerShell：

```powershell
$b = [Convert]::ToBase64String([IO.File]::ReadAllBytes("下载的session文件路径"))
$b | Set-Clipboard
```

到 Settings → Secrets 新建 `IG_SESSION_B64`，粘贴。
然后**删掉 `IG_PASSWORD`**（不再需要）。

## 6. 配置要采集的博主

在仓库根目录新建 `targets.txt`：

```
# 每行一个博主用户名，# 开头是注释
nasa
natgeo
```

## 7. 跑采集

Actions → Run workflow → mode 填 **collect**（或留空）。
之后每天北京时间 03:00 自动跑，结果 commit 到 `data/ig.db`。

## 8. 下载数据

仓库页面打开 `data/ig.db` → Download，或用：

```powershell
git pull
```

## 数据库里有什么

- `profiles`：每次采集一行快照 → 粉丝数、关注数、帖子数（可画粉丝增长曲线）
- `posts`：每帖一行 → 点赞、评论、播放量
