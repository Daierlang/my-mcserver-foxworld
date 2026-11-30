# 酒狐 Minecraft 服务器

酒狐主题服（女仆 + 酒馆玩法）的服务器工作目录：Minecraft 1.21.1 + NeoForge 21.1.267 + Java 21。

**关于版本管理**：本仓库管理服务端配置、部署脚本和模组清单。`mods/` 与 `client/` 整个目录均不入 Git：服务端模组按清单恢复；客户端清单、打包脚本（`pack-client.ps1` / `pack-client.bat`）、加 mod 脚本（`add-client-mod.ps1`）与协作流程已入库，详见 `docs\README.md` §②③；`client/` 运行时资源本身不入 Git。

当前 Git 历史仍含有旧提交中的部分模组和客户端文件；忽略规则不会自动从历史记录中删除它们。新的提交会从仓库当前版本中移除这些文件，但不会改写旧历史，因此仓库历史体积不会因这次清理立即缩小。为避免未经协作者同意而强制改写主分支历史，本次不做历史重写。

## 目录结构

- `mods/`：本地恢复出的服务端模组目录，不入 Git。
- `mods-manifest.txt`：完整清单（文件名 | SHA1 | 来源），记录每个服务端模组的精确文件和哈希。
- `scripts/restore_server_mods.py`：从 Modrinth 恢复并校验模组；手动 mod 已随仓库 `manual-mods\server\` 与 `manual-mods\client\` 分发，脚本自动复制校验。
- `config/`、`defaultconfigs/`：模组配置（含 FTB 任务书 `config/ftbquests/quests/`）
- `config/touhou_little_maid/sites/llm.json.template`：AI 站点配置模板
- `server.properties`：服务器配置
- `user_jvm_args.txt`：JVM 参数（当前最大堆内存 6 GB）
- `start.sh` / `start.bat`：Linux / Windows 启动脚本
- `进服指南.md`：玩家进服及玩法指南

## 不入库的内容（.gitignore）

- `world/`、`backups/`、`logs/`、`crash-reports/`：存档、备份与运行日志，各自服务器本地保存备份。
- `ops.json`、白名单/封禁名单、用户缓存：每台服务器的玩家管理状态，不共享。
- `libraries/`、NeoForge 安装器：可用官方安装器重建。
- `mods/`：全部服务端模组 JAR，由清单恢复。
- `client/`：客户端配置、模组清单、资源包和光影；该目录不入 Git，但客户端清单与打包/加 mod 脚本已入库，9 个手动 mod 随仓库 `manual-mods\client\` 分发。
- `config/touhou_little_maid/sites/llm.json`：可能含 API key；入库的是同目录 `llm.json.template`。

## 用 mods-manifest.txt 恢复 mods

新克隆仓库或本地 JAR 不完整时直接运行恢复脚本即可：脚本按 SHA1 从 Modrinth 获取清单中对应的精确文件，并通过 `--manual-dir` 从仓库自带的 `manual-mods/server/` 按文件名复制并校验全部手动分发 JAR，无需再人工下载。需要 Python 3.11 或更新版本：

```sh
python scripts/restore_server_mods.py --manual-dir manual-mods/server
python scripts/ci_validate.py --check-local-mods
```

Windows 使用 `py -3 scripts\restore_server_mods.py --manual-dir manual-mods\server`。手动分发项会按文件名匹配、从 `--manual-dir` 指定目录复制并校验 SHA1，缺失才告警。新增或更换模组时，同步更新清单中的文件名、SHA1 和来源。

## 启动

- Linux：`chmod +x start.sh && ./start.sh`
- Windows：双击 `start.bat`

首次运行需先安装 NeoForge 21.1.267 服务端（`java -jar neoforge-21.1.267-installer.jar --installServer`，安装器不入库），并确认 `eula.txt` 已接受。

## 女仆 AI 配置（llm.json）

真配置 `config/touhou_little_maid/sites/llm.json` 含 API key，不入 Git。新环境恢复步骤（详见模板内注释）：

1. 复制 `llm.json.template` 为同目录 `llm.json`。
2. 在要用的站点（如 deepseek）填入 `"secret_key"`，把 `"enabled"` 改为 `true`。
3. 重启服务器生效。

切勿把带 key 的 llm.json 提交到任何仓库。

## 客户端整合包

客户端 `client/` 运行时资源整体由 `.gitignore` 排除，但整合包发布流程已建立：维护者双击 `scripts\pack-client.bat`（或运行 `scripts\pack-client.ps1`）产出 `dist\酒狐客户端_<版本>.zip`；协作者在 PCL 安装 NeoForge 1.21.267 后解压覆盖到独立版本目录即玩。新增/更换客户端 mod 用 `scripts\add-client-mod.ps1` 登记清单。完整协作流程见 `docs\README.md`。手动 mod 已随仓库 `manual-mods\client\` 分发，打包脚本自动复制校验；但 `client/` 其余配置/资源包/光影仍需本地完整目录，协作者自身 clone 不含这些资源，需从维护者获取打包好的 ZIP。

NeoForge 服务端要求连接的客户端也安装 NeoForge；未安装 NeoForge 的原版客户端会在握手阶段被拒绝。因此客户端联机测试必须启动真正的 NeoForge 客户端，普通协议机器人不等同于真实模组客户端。

## Docker 部署（Linux）

仓库提供 Compose 配置和 Linux 部署脚本：固定版本的 `itzg/minecraft-server` 运行 Minecraft/NeoForge；仓库配置与模组作为只读输入，运行数据独立保存在 `/srv/jiuhu/data`。部署脚本会获取指定 Git ref、恢复并校验模组、预拉镜像、备份数据、更新容器并等待服务端启动完成；启动失败时会尝试恢复数据和上一部署版本。

首次部署前，在目标服务器准备目录并以有 Docker 权限的普通用户操作：

```sh
sudo install -d -o "$USER" -g "$(id -gn)" /opt/jiuhu
git clone https://github.com/Daierlang/my-mcserver-foxworld.git /opt/jiuhu/deploy
cd /opt/jiuhu/deploy
chmod +x scripts/deploy-server.sh
```

若迁移现有服务器，先停掉旧服，再把必须保留的世界、玩家资料和管理名单迁移到 `/srv/jiuhu/data`；不要把生产数据放进 Git 工作区。部署脚本要求数据目录已存在且部署用户可写，避免因目录缺失而意外生成空世界；新建空世界时，也需先显式创建该目录。确保容器 UID/GID 与目录权限匹配。第一次执行会检查 25565 端口是否仍被旧服务占用。

部署最新 `main`：

```sh
./scripts/deploy-server.sh
```

也可以部署一个已发布的 tag/分支，例如 `./scripts/deploy-server.sh v1.0.0`。备份保留在 `/srv/jiuhu/backups/deploy/`，旧版本保留在 `/opt/jiuhu/releases/`；当前脚本不自动清理它们。部署前务必确认磁盘空间充足。部署脚本会拉取版本，但**不会自动定时运行**；先手动触发，流程稳定后再配置 systemd timer。

这套 Docker 部署尚未在目标 Linux 服务器上实际运行；首次迁移前应确认目标 CPU 架构与 Compose 中固定的镜像 digest 匹配，检查目录权限并确认备份可用。世界、备份、玩家资料及密钥不发布到仓库或镜像。

## CI/CD（建设中）

完整设计、当前限制和后续阶段见 [CI-CD-PLAN.md](./CI-CD-PLAN.md)。

当前服务器 CI（`.github/workflows/ci.yml`）在 Pull Request、push 和手动触发时运行：

- 检查 shell 脚本语法、启动所需文件、模组清单格式与哈希格式，以及 JSON/JSON5/TOML 配置语法；运行校验器单元测试。
- **GitHub Actions 暂不运行服务端启动、客户端启动或客户端加入测试。** 之前的无模组 NeoForge bootstrap 不能代表真实模组服，而且会增加 CI 运行时间；完整开服和联机验收改由开发者在本地使用实际模组包完成。

本地复现静态检查（Python 3.11+）：

```sh
python -m pip install -r requirements-ci.txt
python scripts/ci_validate.py
python -m unittest discover --start-directory tests --pattern "test_*.py"
```

本地已有 `mods/` 时，可额外核对每个 JAR 与 manifest 中的 SHA1：`python scripts/ci_validate.py --check-local-mods`。

### 本地手动验收（服务端与客户端）

每次修改服务端/客户端模组、配置或版本后，在本地用实际整合包做以下验收。使用临时测试目录和新世界，不要直接使用生产服务器目录或生产世界：

1. 确认服务端与客户端均为 Minecraft 1.21.1、NeoForge 21.1.267，并准备好对应的完整模组包。服务端本地有 `mods/` 时，先运行 `python scripts/ci_validate.py --check-local-mods` 检查 JAR 是否匹配服务端清单。
2. 在隔离的临时服务端目录中启动实际 NeoForge 服务端，观察 `logs/latest.log`，确认完成启动且没有模组加载失败或持续崩溃；保持服务端运行以供客户端连接。
3. 使用 PCL 启动匹配的 NeoForge 客户端，确认客户端能进入主菜单且没有模组加载错误。
4. 从该客户端连接正在运行的测试服务端，确认握手成功并进入世界；简单移动、交互，并按本次变更测试相关模组功能。测试结束后正常退出客户端，再正常停止服务端。
5. 记录测试使用的 Minecraft/NeoForge 版本、模组清单状态和失败现象。日志可能含玩家 IP 或其他本地信息，不要未经检查就提交或外传。

生产部署流程：

1. 在本地执行上面的真实模组服与客户端联机验收，提交并合并通过 CI 的变更。
2. 由维护者在服务器上手动运行部署脚本；服务器从公开仓库拉取版本，不通过 GitHub Actions/SSH 直接部署。

自动服务端启动测试和客户端联机测试当前未启用；完整模组服与客户端联机仍由开发者本地验收。Docker 部署脚本已加入仓库，但尚未在目标服务器实跑；完成首次隔离迁移验证前，现有部署方式仍可作为生产回退方案。

流程设计参考：

- [itzg/docker-minecraft-server](https://github.com/itzg/docker-minecraft-server)：NeoForge 容器安装和固定版本测试样例。
- [mc-modpack-template](https://github.com/Furglitch/mc-modpack-template/blob/main/.github/workflows/modpack-build.yml)：Packwiz 分别导出客户端与服务端包。
- [NeoForge 1.21.x NetworkRegistry](https://github.com/neoforged/NeoForge/blob/1.21.x/src/main/java/net/neoforged/neoforge/network/registration/NetworkRegistry.java)：客户端/服务端 modded 握手实现。

## 协作注意事项

- `world/` 不共享：各自维护本地存档与备份，绝不提交或覆盖他人的 world。
- 备份、日志不入 Git，在各服务器上单独保存。
- `server.properties` 当前 `online-mode=false` 且白名单关闭（离线模式），公开部署前确认访问控制方案；日志含玩家 IP，勿提交或外传。

## 协作者操作流程

任务认领方式、状态定义和迁移到 GitHub Issues 的规则见 [协作任务清单.md](./协作任务清单.md)。

### 获取并启动客户端

1. 向维护者获取当前确认可用的客户端整合包 ZIP（由维护者双击 `scripts\pack-client.bat` 产出）；客户端 `client/` 资源不在 Git 克隆内容中。
2. 确认整合包对应 Minecraft 1.21.1 和 NeoForge 21.1.267。在 PCL 中使用独立版本目录，将 ZIP 内的 `mods/`、`config/`、`resourcepacks/`、`shaderpacks/` 和可选的 `options.txt` 解压到该目录。`options.txt` 会覆盖本地设置；不需要时可不复制。
3. 从 PCL 启动该 NeoForge 版本，先确认能进入主菜单且没有模组加载错误。原版客户端不能加入 NeoForge 服务端。

### 本地测试服务端和联机

修改模组、配置或版本后，按上方“本地手动验收（服务端与客户端）”执行完整测试：使用隔离目录和新世界启动完整服务端，再由匹配的 NeoForge 客户端连接并进入世界。不得使用生产服目录或生产世界测试。

### 提交协作变更

1. 从最新主分支创建自己的分支，只提交需要共享的配置、清单、脚本或文档；不要提交 `mods/` 中的 JAR、世界存档、备份、日志、玩家资料或含密钥的配置。
2. 本地运行静态校验和单元测试：

   ```powershell
   python scripts\ci_validate.py
   python -m unittest discover --start-directory tests --pattern "test_*.py"
   ```

   新克隆仓库后，先运行 `python scripts\restore_server_mods.py --manual-dir manual-mods\server` 获取 Modrinth 模组并从仓库自带目录复制手动分发 JAR，再运行 `python scripts\ci_validate.py --check-local-mods` 校验完整模组包，无需人工下载。
3. 若变更涉及模组或配置，完成前述本地开服、客户端启动和加入测试。在 Pull Request 中说明改了什么、使用的 Minecraft/NeoForge 版本及测试结果；GitHub CI 只做静态校验，不会替代这些本地测试。
4. 由维护者审核并负责生产部署。协作者不要直接覆盖生产服务器文件或世界；部署前备份和部署操作按“Docker 部署”一节执行。

### 客户端内容协作状态

客户端 `client/` 运行时资源不入 Git，协作者 clone 不含该目录，需向维护者获取打包好的 ZIP；但客户端清单、打包脚本（`pack-client.ps1` / `pack-client.bat`）、加 mod 脚本（`add-client-mod.ps1`）与协作流程已入库，9 个手动 mod 随 `manual-mods\client\` 分发。维护者用打包脚本产出 ZIP、协作者用 PCL 解压覆盖的完整流程见 `docs\README.md` §②③。

