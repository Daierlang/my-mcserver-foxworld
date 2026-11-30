# 酒狐 MC 服务器 CI/CD 流程

本文记录当前流程、已实现的检查和后续建设目标。生产部署由维护者在服务器上手动触发部署脚本。

## 目标与边界

- 为 Minecraft 1.21.1 + NeoForge 21.1.267 服务器配置建立可复现的 CI/CD 流程。
- CI 在隔离的临时目录或容器中运行，不读取、上传、修改或覆盖生产 `world/`、`backups/`、玩家名单及日志。
- 把“服务端启动成功”和“真实 NeoForge 客户端成功加入”作为不同级别的测试。
- 部署不由 GitHub Actions 触发；服务器主动拉取通过 CI 的 Git ref，维护者手动执行。
- 自动化未在目标服务器验证前不替代现有生产部署方式；首次迁移前确认备份、回滚和数据目录保护方案。

## 仓库现状与限制

- 仓库主要包含服务器配置和模组清单，没有 Gradle/Maven 源码构建项目。
- `libraries/`、NeoForge 安装器和 `mods/` 被 `.gitignore` 排除；干净 checkout 中没有服务端模组 JAR。
- `mods-manifest.txt` 记录了服务端模组的文件名与 SHA1；部署时通过恢复脚本从 Modrinth 下载或从仓库中的手动模组目录恢复，并逐一校验哈希。
- `client/` 目前保存客户端配置和模板，没有完整启动器 profile 或客户端模组 JAR；也没有可靠的客户端/服务端 mod side 清单。
- 仓库为公开 GitHub 仓库。客户端分发优先使用可复现的 manifest/profile；只有确认允许再分发的模组 JAR 才考虑入库。官方 Minecraft 游戏客户端和游戏库不提交。
- NeoForge 1.21.x 会拒绝未运行 NeoForge 的 vanilla 客户端。因此普通原版客户端或 vanilla 协议机器人不能替代真正的 NeoForge 客户端联机测试。

## CI 流程

### 阶段 1：PR 快速校验（已实现）

Pull Request、push 和手动触发时运行：

- 使用 `bash -n` 检查仓库内 shell 脚本。
- 检查启动脚本引用、EULA、必需文件和模组清单格式，包括 SHA1 格式、重复项及声明数量。
- 检查 JSON/JSON5/TOML 配置语法。
- 对有本地 `mods/` 的环境，可使用 `python scripts/ci_validate.py --check-local-mods` 对照清单校验全部 JAR SHA1；GitHub clean checkout 不包含这些 JAR，因此 CI 不会声称验证了模组二进制。

### 阶段 2：本地真实服务端与客户端验收（当前手动）

GitHub Actions 暂不运行 NeoForge bootstrap、完整模组服启动或客户端加入测试。之前设计的 bootstrap 不包含模组，只能证明干净 NeoForge 服务端启动；它不能代替真实模组服验收，且会增加 CI 时间。开发者应在本地使用实际整合包和临时测试世界完成验收，步骤见 README 的“本地手动验收（服务端与客户端）”。

本地验收包括：核对服务端 JAR 与 manifest SHA1；在隔离目录启动完整服务端并确认成功启动、无模组加载失败；启动对应 NeoForge 客户端；从客户端连接测试服并确认进入世界，再验证与改动相关的功能。不得使用生产世界做测试。

若将来考虑恢复自动化，应先具备所有模组的稳定、版本固定、合法下载来源并验证 JAR 哈希；客户端自动化还需证明客户端运行、测试账号/认证策略及连接流程在 CI runner 上稳定。单纯服务器启动、ping 或 vanilla bot 连接均不能作为完整客户端联机测试。

## Docker 部署流程（脚本已加入；目标服务器验证待做）

- 使用固定版本的 `itzg/minecraft-server` 容器运行 NeoForge，不构建自定义运行时镜像。
- `compose.yaml` 固定 Minecraft 1.21.1、NeoForge 21.1.267 和容器镜像；绑定挂载仓库版本中的 `mods/`、`config/`、`defaultconfigs/`、`tlm_custom_pack/`、`server.properties` 作为发布输入。
- 世界、玩家数据和运行时文件放在独立宿主机目录 `/srv/jiuhu/data`，不在仓库 checkout 内。
- `scripts/deploy-server.sh [ref]` 默认获取 `origin/main`，也可指定 tag/分支。脚本在 `/opt/jiuhu/releases/<commit>/` 生成不可变版本目录，恢复模组并校验 SHA1、校验 Compose、预拉镜像后，才停止现有容器并备份数据。
- 新版本启动后等待日志中的 `Done (`。超时或容器退出时，脚本保留失败数据目录，尝试恢复备份并启动上一部署版本。旧版本和备份暂不自动清理。
- 脚本要求持久数据目录事先存在且部署用户可写，避免目录缺失时意外创建空世界；部署前需确认固定镜像 digest 与目标 CPU 架构匹配。
- 当前没有 systemd timer；部署由维护者在服务器上手动触发。首次迁移需先停旧服并迁移现有世界/玩家数据，不能直接让容器初始化空世界替代生产数据。
- 部署脚本和 Compose 尚未在目标 Linux 服务器实跑；正式迁移前需先确认目录权限、磁盘备份空间，并执行一次可回滚的隔离验证。

安全边界：部署凭据不交给 GitHub Actions；服务器主动从公开仓库拉取，不开放入站 SSH。容器数据卷不来自 Git；禁止用 `down -v` 或带删除选项的同步覆盖持久数据。自动化定时部署需等首次迁移、备份恢复和回滚流程验证后再启用。

## 参考实践

- [itzg/docker-minecraft-server](https://github.com/itzg/docker-minecraft-server)：NeoForge 容器安装和固定版本测试样例。
- [mc-modpack-template](https://github.com/Furglitch/mc-modpack-template/blob/main/.github/workflows/modpack-build.yml)：使用 Packwiz 分别导出客户端与服务端包。
- [GTNewHorizons/DreamAssemblerXXL](https://github.com/GTNewHorizons/DreamAssemblerXXL/blob/master/.github/workflows/daily-modpack-build.yml)：以 manifest 组装客户端/服务端产物，并拆分构建、测试和发布阶段。
- [BentoBoxWorld/Challenges E2E workflow](https://github.com/BentoBoxWorld/Challenges/blob/master/.github/workflows/e2e.yml)：Paper 服务端 + Mineflayer 的较重 E2E 设为手动运行；此插件生态案例不代表 Mineflayer 能加入 NeoForge。
- [NeoForge 1.21.x NetworkRegistry](https://github.com/neoforged/NeoForge/blob/1.21.x/src/main/java/net/neoforged/neoforge/network/registration/NetworkRegistry.java)：说明未运行 NeoForge 的客户端会被网络协商拒绝。
- [NotQuests E2E workflow](https://github.com/AlessioGr/NotQuests/blob/master/.github/workflows/e2e.yml)：区分服务端命令测试与客户端测试。
