# mixin 兼容报告——致作者（maid_cute_activity × More Animation）

- 环境：MC 1.21.1 + NeoForge 21.1.267（酒狐服务器）
- 涉及 mod：maid_cute_activity 1.0.3.1（作者：爽風kaze）、maid_cute_activity_patch 1.4.1、moreanimation（More Animation）1.6.0（作者：JumDa5he / 1819919010-star）
- 日期：2026-12-07

---

## 中文版

【兼容报告】maid_cute_activity 1.0.3.1 × More Animation 1.6.0 mixin 签名不匹配（GameLostAnimationMixin）

环境：MC 1.21.1 + NeoForge 21.1.267，服务端，已装 maid_cute_activity 1.0.3.1、maid_cute_activity_patch 1.4.1、moreanimation 1.6.0。

启动日志 WARN：

```
Mixin apply for mod maid_cute_activity failed ... GameLostAnimationMixin
InvalidInjectionException: Invalid descriptor: Expected (EntityMaid,String,CallbackInfoReturnable)V but found (UUID,String,CallbackInfoReturnable)V
```

复现：同时安装上述三 mod 启动即出现（隔离副本验证，69 jar 全加载、0 崩溃，仅此一条 WARN）。

分析：moreanimation 1.6.0 的 `GameLostAnimation.canClaim` 签名为 `(UUID,String,CallbackInfoReturnable)V`（与 GitHub master/1.0.2 一致），而 maid_cute_activity 的 GameLostAnimationMixin 按旧签名 `(EntityMaid,String,CallbackInfoReturnable)V` 编译（GitHub 1.21 分支 1.3.0 为此签名）。

影响：仅「女仆丢失/游戏失败」动画联动失效，其余功能全部正常，非致命。

期望：maid_cute_activity 后续版本适配 moreanimation ≥1.6.0 的 `canClaim(UUID,...)` 签名。

---

## English

[Compat report] maid_cute_activity 1.0.3.1 × More Animation 1.6.0 mixin descriptor mismatch (GameLostAnimationMixin)

Environment: MC 1.21.1 + NeoForge 21.1.267, dedicated server, with maid_cute_activity 1.0.3.1, maid_cute_activity_patch 1.4.1, moreanimation 1.6.0.

Startup log WARN:

```
Mixin apply for mod maid_cute_activity failed ... GameLostAnimationMixin
InvalidInjectionException: Invalid descriptor: Expected (EntityMaid,String,CallbackInfoReturnable)V but found (UUID,String,CallbackInfoReturnable)V
```

Repro: happens at startup whenever the three mods are installed together (verified in an isolated copy: all 69 jars loaded, 0 crashes, this WARN is the only issue).

Analysis: in moreanimation 1.6.0, `GameLostAnimation.canClaim` has signature `(UUID,String,CallbackInfoReturnable)V` (same as the master/1.0.2 branch on GitHub), while maid_cute_activity's GameLostAnimationMixin was compiled against the older `(EntityMaid,String,CallbackInfoReturnable)V` (that is the signature on the GitHub 1.21 branch at 1.3.0).

Impact: only the maid "game lost" animation linkage is broken; everything else works fine, non-fatal.

Request: please adapt a future maid_cute_activity build to the `canClaim(UUID,...)` signature used by moreanimation ≥ 1.6.0.

---

## 未找到 / 未验证项

- maid_cute_activity >1.0.3.1 官方修复版：**未找到**（蓝奏云链接存在但版本号未标注、未验证；CurseForge 未上架——作者自述「curseforge 驳回我的项目了」；MC百科未收录）。
- moreanimation 1.4.x / 1.5.x / 1.6.0 源码：**未找到**（GitHub 仓库 1.21 分支止于 1.3.0 时代提交 042748b，2026-10-10；Releases 为空，无 tags 可查）。
- 签名从 `(EntityMaid,String)` 改回 `(UUID,String)` 的确切版本：**未验证**（仅由 1.6.0 运行时 `InvalidInjectionException` 反推；GitHub 上 1.0.2(master) 为 UUID、1.3.0(1.21 分支) 为 EntityMaid）。
