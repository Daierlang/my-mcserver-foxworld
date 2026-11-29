 酒狐服务器文档与脚本总索引

> 本索引面向新机器部署与日常维护。所有路径均为**仓库相对路径**；全文以实测为准，查不到的标「缺失/待确认」，不编造。
> 基线：Minecraft Java 1.21.1 + NeoForge 21.1.267 + Java 21；服务端 66 个 jar（`scripts/server-mods-manifest.txt` 实测，55 个 Modrinth + 11 个手动），客户端清单 128 个 jar（`client/client-mods-manifest.txt`，该文件不入 Git）。11 个服务端手动 jar 与 9 个客户端手动 jar 已随仓库 `manual-mods\server\` 与 `manual-mods\client\` 分发，clone 即得，无需再人工下载。
> 维护约定：完成一项修改即 `git add` + `git commit`（中文 message）+ `git push origin daierlang1`；任务书 snbt、jar、config 逻辑值、llm.json 一律不改。

---

## ① 文档总清单（用途 + 可信度）

| 文档（相对路径） | 用途 | 可信度 | 备注 |
| --- | --- | --- | --- |
| `docs/README.md` | 本索引：文档/脚本/部署/git/手工项总入口 | 可信（索引） | 新增 |
| `docs/酒狐服务器搭建与运营手册v3.md` | **主手册**：版本基线、快速启动、模组清单、玩法联动、配置、任务书、故障排查 | 可信（以实装为准） | v3 已按实测修正 55+11、补一键下载；仍有附录「待确认」项 |
| `docs/酒狐功能断言审计清单.md` | 29 条功能断言的 A/B/C/D 分类审计与勘误记录 | 可信 | 服务端/客户端两份 `en_us.snbt` 勘误已入库 |
| `docs/模组功能深挖.md` | TLM 生态、酒馆、BOSS、扩展模组功能逐项调研 | 可信（jar/config 实读） | 「待确认」处已显式标注 |
| `docs/BOSS与扩展模组调研.md` | BOSS 线与候选扩展模组调研（Modrinth/MC百科核对） | 可信（调研，未安装） | 纯调研，不代表已实装 |
| `docs/迁移报告.md` | 客户端配置/光影/资源包从参考包迁移到 NeoForge 客户端的记录 | 可信（操作记录） | 记录 2026-11-26 的实际迁移 |
| `docs/v5_任务书全内容覆盖审计报告.md` | FTB Quests 16 章 168→208 任务的补齐与校验报告 | 可信 | 原始文件名 `v5_report.md`，入仓时重命名 |
| `docs/archive/_dl_mods.ps1` | 旧服务端下载脚本（61 行、29 硬编码 slug、`Invoke-WebRequest`、无 SHA1） | **废弃** | 已 `git mv` 至 archive 并加废弃头；改用 `scripts/download-server-mods.ps1` |
| `README.md`（仓库根） | 仓库总说明：目录结构、mods 恢复、启动、llm.json 模板 | 可信 | 权威入口之一 |
| `进服指南.md`（仓库根） | 玩家进服与玩法指南 | 可信（2026-11 已按 v3 实装勘误） | 已修正 66/128 模组数、v3 手册、白名单需服主开启、无 NPC 买酒、任务书 16 章 208 任务 |
| `CI-CD-PLAN.md`（仓库根） | CI/CD 流程现状与后续目标 | 存疑（建设未完成） | 自动化仍在建设中，生产以人工部署为准 |
| `协作任务清单.md`（仓库根） | 协作任务记录模板 | 可信（流程文档） | 任务多时再迁 GitHub Issues |
| ~~`Linux迁移部署清单.md`~~ | 手册 §0/§9 引用 | **缺失** | 仓库与工作目录均未找到此文件；Linux 部署步骤以本索引 §③ 为准 |

> 仓库内还有两个非 md 交付文件：`mods-manifest.txt`（服务端清单）、`requirements-ci.txt`（CI 依赖）。`default-workspace` 中的 super-agent 报告、闲鱼/崩溃修复报告等非酒狐交付文档未入仓。

原交付文档保留在 `C:\Users\1\Documents\deepseek-harness\default-workspace\`，仅复制入仓、不删除原件；复制后除手册 v3 与审计清单因入仓勘误做了有意修改外，其余四个文件 SHA256 与原件一致。

---

## ② 脚本总清单（用途）

| 脚本（相对路径） | 用途 |
| --- | --- |
| `scripts/download-server-mods.ps1` + `scripts/download-server-mods.bat` | **服务端 mod 一键下载（新）**：清单驱动，`-ModsDir` / `-Manifest` 参数；SHA1 匹配即跳过；Modrinth 用 `curl.exe` 反查并下载、校验不符即删并报错；手动项优先从仓库 `manual-mods\server\` 复制并校验 SHA1，仍缺失才警告；失败退出码 2。`.bat` 为纯 ASCII 双击包装。 |
| `scripts/server-mods-manifest.txt` | 新脚本使用的服务端清单：66 条「文件名\|SHA1\|来源」，SHA1 实测，55 条 Modrinth 已用 `curl.exe` 调 `api.modrinth.com/v2/version_file/<sha1>?algorithm=sha1` 验证可用（55/55），11 条标注「手动下载」（已随仓库 `manual-mods\server\` 分发）。 |
| `mods-manifest.txt`（仓库根） | 旧服务端清单（71 行 / 66 jar），`restore_server_mods.py` 与 CI 使用；与 `scripts/server-mods-manifest.txt` 同源。 |
| `scripts/restore_server_mods.py` | Python 版恢复脚本：按根清单从 Modrinth 恢复并校验 SHA1；加 `--manual-dir manual-mods/server` 可从仓库自带目录按文件名复制并校验全部手动分发 JAR，clone 后无需人工下载。 |
| `scripts/ci_validate.py` | CI 校验：检查入库元数据、清单格式与配置格式，可 `--check-local-mods`。 |
| `scripts/pack-client.ps1` + `scripts/pack-client.bat` | 客户端整合包打包到 `dist\酒狐客户端_<版本>.zip`（需本地完整 `client/` 资源；`client/` 不入 Git）。 |
| `scripts/add-client-mod.ps1` | 登记新客户端 mod：算 SHA1 → `curl.exe` 反查 Modrinth slug → 追加到 `client/client-mods-manifest.txt`（客户端清单不入 Git）。 |
| `start.bat` / `start.sh` | 服务器启动（Windows / Linux）。`start.bat` 使用 Oracle Java 路径并把控制台写入 `logs/start_console.log`；`start.sh` 需 `chmod +x`、保持 LF/UTF-8 无 BOM，建议 screen/tmux 常驻。 |
| `run.bat` / `run.sh` | NeoForge 安装器生成的原始启动脚本，保留备查。 |
| `.github/workflows/ci.yml` | CI：shell 语法检查、`ci_validate.py` 清单校验；不触碰生产存档/日志。 |

---

## ③ 新机器部署完整步骤

### Windows

1. 安装 **Java 21**；确认 `start.bat` 里的 `JAVA_CMD` 指向本机 `java.exe`（默认 `C:\Program Files\Common Files\Oracle\Java\javapath\java.exe`），不符则编辑该文件。
2. 下载 NeoForge 21.1.267 服务端 installer（不入 Git），运行 `java -jar neoforge-21.1.267-installer.jar --installServer` 生成 `libraries/`。
3. clone 本仓库（或复制仓库内容）到服务器目录，确认 `eula.txt` 已接受。
4. **双击 `scripts\download-server-mods.bat`**：按 `scripts/server-mods-manifest.txt` 下载并校验服务端 mod；11 个手动项由脚本自动从仓库 `manual-mods\server\` 复制并校验 SHA1，clone 后无需人工下载。
5. 从 `config/touhou_little_maid/sites/llm.json.template` 复制生成同目录 `llm.json`，填入 DeepSeek `secret_key`（见 §⑤-1）。
6. 按需要设置 `server.properties` 与白名单（见 §⑤-2）。
7. 双击 `start.bat` 启动；控制台输出见 `logs\start_console.log`，退出码会显示。
8. 控制台执行 Chunky 预生成与边界（见 §⑤-3）。

### Linux

1. 安装 Java 21（如 `apt install openjdk-21-jre-headless`），确认 `java -version` 可用。
2. 下载 NeoForge 21.1.267 installer，`java -jar neoforge-21.1.267-installer.jar --installServer`；`chmod +x start.sh`。
3. clone 本仓库，确认 `eula.txt` 已接受；`start.sh` 必须保持 LF 换行、UTF-8 无 BOM。
4. 恢复服务端 mod：本仓库已验证的 Windows 一键脚本依赖 `curl.exe`；Linux 请用 `python3 scripts/restore_server_mods.py --manual-dir manual-mods/server` 按根 `mods-manifest.txt` 恢复并校验，脚本会自动从仓库自带的 `manual-mods/server/` 复制并校验 11 个手动项，无需人工下载；再 `python3 scripts/ci_validate.py --check-local-mods`。（若在 Linux 装 `pwsh` 并把脚本里的 `curl.exe` 改为 `curl`，也可复用一键脚本；未在本机实测该变体。）
5. 生成并填写 `config/touhou_little_maid/sites/llm.json`（见 §⑤-1）。
6. 设置 `server.properties` / 白名单（见 §⑤-2）。
7. 建议 `screen -S mc ./start.sh` 或 `tmux new -s mc ./start.sh` 后台常驻；Ctrl+A D / Ctrl+B D 脱离，关服可控制台 `stop`。
8. 执行 Chunky 预生成与边界（见 §⑤-3）。

> 手动 mod 清单以 `scripts/server-mods-manifest.txt` 中「手动下载」标记为准，共 11 条（已随仓库 `manual-mods\server\` 分发）；不要照旧文档里的「7 条」。

---

## ④ Git 里有什么 / `.gitignore` 排除了什么

**入库（可 clone 即得）**：`docs/`（含本索引与归档脚本）、`scripts/`（全部脚本与清单）、`manual-mods/`（服务端 11 + 客户端 9 个手动下载 jar，clone 即得）、`config/` 与 `defaultconfigs/`（含 FTB 任务书 `config/ftbquests/quests/` 与女仆 AI 模板）、`tlm_custom_pack/`（模型包）、`tests/`、`.github/workflows/ci.yml`、`README.md`、`进服指南.md`、`协作任务清单.md`、`CI-CD-PLAN.md`、`server.properties`、`user_jvm_args.txt`、`start.bat`/`start.sh`/`run.bat`/`run.sh`、`eula.txt`、`mods-manifest.txt`、`requirements-ci.txt`。

**`.gitignore` 排除（运行时/本地状态，不提交）**：`mods/`、`client/`、`dist/`、`world/`、`backups/`、`logs/`、`crash-reports/`、`libraries/`、NeoForge installer jar 与 `installer.log`、`ops.json`/`whitelist.json`/`banned-*.json`/`usercache.json`、`config/touhou_little_maid/sites/llm.json`（可能含 key；入库的是 `llm.json.template`）、`config/ftbquests/quests_backup_*/`、`__pycache__/`、`*.pyc`。

注意：历史提交中仍可能含有旧版本的 mod/客户端文件；忽略规则不改写历史，本次也不做历史重写。`scripts/__pycache__/ci_validate.cpython-312.pyc` 与 `tests/` 下一个 pyc 是历史遗留的已追踪文件，本次整理未触碰。

---

## ⑤ 用户必须自己动手的项

1. **两端 DeepSeek key**：服务端与客户端的 `config/touhou_little_maid/sites/llm.json` 中 deepseek 站点已 `enabled:true`，但 `secret_key` 为空——不填 key AI 聊天不可用。需用户各填一次并重启两端生效。TTS/STT 站点（fish-audio、gpt-sovits 等）未配置，语音对话默认不可用（可选补齐，非启动必需）。
2. **白名单**：`server.properties` 当前离线模式（`online-mode=false`）；白名单开关与名单由服主决定，进服指南中「白名单已关」是旧陈述。按需 `/whitelist add <名>` 与 `/whitelist on`，并自行维护 `whitelist.json`（不入 Git）。
3. **Chunky 预生成 + 边界**：首次开荒后在控制台执行 `/chunky radius 3000` → `/chunky start` → `/chunky border add 3000`（约 10–30 分钟）。不做也能进服，但远处区块会边走边生成。
4. **11 个手动下载 mod（已解决）**：已随仓库 `manual-mods\server\`（服务端）与 `manual-mods\client\`（客户端 9 个）分发，clone 即得，无需人工下载；`restore_server_mods.py --manual-dir manual-mods/server` 与两个 PowerShell 脚本均会自动复制并校验 SHA1。
5. **客户端整合包分发**：`client/` 不入 Git，但 9 个手动下载 jar 已随仓库 `manual-mods\client\` 分发；`pack-client.ps1` 优先从该目录复制并校验 SHA1，clone 后即可打包，其余资源仍需本地 `client/` 目录；分发方案由用户确定。
6. **Linux 一键脚本变体未实测**：Linux 端请用 Python 恢复脚本（§③），或自行把 `curl.exe` 换成 `curl` 后实测再用于生产。

---

## 附：目录结构速览（top 2–3 层）

```
E:\酒狐Server\
├─ .github/workflows/ci.yml        # CI：语法+清单校验
├─ docs/                           # 本索引 + 5 份交付文档 + archive/
│  ├─ README.md                    # 本文件
│  ├─ 酒狐服务器搭建与运营手册v3.md
│  ├─ 酒狐功能断言审计清单.md
│  ├─ 模组功能深挖.md
│  ├─ BOSS与扩展模组调研.md
│  ├─ 迁移报告.md
│  ├─ v5_任务书全内容覆盖审计报告.md
│  └─ archive/_dl_mods.ps1         # 废弃脚本
├─ scripts/                        # 一键下载/恢复/打包/登记/CI 校验
├─ manual-mods/                    # 手动下载 jar（入库）：server\ 11 + client\ 9
├─ config/, defaultconfigs/        # 模组配置 + FTB 任务书 + llm.json 模板
├─ tlm_custom_pack/                # 女仆模型包（入库）
├─ tests/                          # 校验测试
├─ mods/                           # 服务端 66 jar（不入库）
├─ client/                         # 客户端资源（不入库）
├─ libraries/                      # NeoForge 运行库（不入库）
├─ world/, backups/, logs/, crash-reports/   # 运行时产物（不入库）
├─ patchouli_books/                # 手册书本地数据
├─ README.md / 进服指南.md / CI-CD-PLAN.md / 协作任务清单.md
├─ mods-manifest.txt              # 清单（根版）
├─ server.properties / user_jvm_args.txt / eula.txt
├─ start.bat / start.sh / run.bat / run.sh
└─ .gitignore
```
