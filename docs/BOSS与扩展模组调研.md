# BOSS 与扩展模组调研（酒狐服 · MC 1.21.1 + NeoForge 21.1.267）

> 性质：纯调研，只读不装。调研日期：2026-11-27。核实标准：模组候选一律经 Modrinth API 确认 `game_versions` 含 1.21.1 且 `loaders` 含 neoforge；BOSS 机制以 MC百科 / 官方 wiki / 源码为准。不确定处标「待确认」，未编造任何数据。

---

## A. 星之魔女酒狐（万法皆通 / touhou_little_maid_spell 自带 BOSS）

**基本信息**（[MC百科词条](https://www.mcmod.cn/item/1006007.html)）
- 实体：`touhou_little_maid_spell:stellar_witch`；HP 600、护甲 12 / 韧性 8、近战 10、追踪半径 48 格、击退抗性 0.8。
- **不会杀死玩家**：玩家 HP ≤1 时战斗即结束，适合轻量服调性（败者不死，惩罚友好）。

**完整流程（玩家现在就能打）**
1. **星落之庭**（`touhou_little_maid_spell:starfall_garden`）：主世界出生点 200~500 格内的浮空岛白色建筑，「魔女足迹」系列初始结构，靠近触发成就【启程之地】（[词条](https://www.mcmod.cn/item/1005983.html)）。二层书库战利品桶可开出 1~2 本随机附魔书；三层魔女房间紫水晶簇后的桶里有**观星罗盘**，书桌下桶里有蛋糕+**空魂符**；顶端星仪下的桶里有**星陨石×1 + 奥术源质×8**。
2. 用**观星罗盘**定位末地结构**星途终岸**（`touhou_little_maid_spell:stellar_endshore`，生成在末地小型岛屿/荒地上空 Y≈150；1.9.2+ 在 (±800,200,0)/(0,200,±800) 四选一，[词条](https://www.mcmod.cn/item/1006008.html)）。
3. 手持**星芒短剑**右键魔女触发挑战。

**战斗要点**
- 二阶段（HP 50%）：切换星影长剑近战 + 虚空伤害；HP 25% 固定释放大招「奇点归墟」。
- 推荐**星锚珍珠**抵抗虚空伤害并造成眩晕窗口。

**掉落与收益**（这就是 BOSS 收益的答案）
- 必定：1200 经验、音乐唱片、星云核心、星荧花簇×10、发光浆果×6、奥术源质×6；15% 概率各类保护饰品。
- 限制：女仆伤害占比 >60% 或使用真伤手段（混沌之书/梦云水晶）则**不掉星云核心**——设计上强制玩家亲自参战。
- **绿宝石交易**（LC 经济天然接口）：胜前卖墨水/附魔书（经验修补、保护Ⅳ）；胜后解锁传说墨水 50 绿、星锚珍珠 16 绿、法帽 32 绿、星影法杖/长剑（16 绿+星云核心）、专属法术卷轴 10 绿。
- **誓约终局**：3 次常规胜利（其中 1 次玩家伤害占比 100%）+ 手持**归星**（星陨石×1+秘银锭×4 合成，[词条](https://www.mcmod.cn/item/1005572.html)）右键魔女 → 获得女仆版**星之魔女魂符**（60HP，自带星影长剑/法杖/法帽/龙鳞法术书），每只仅一次。
- 管理命令：`/maidspell_winefox @e destroy`。

---

## B. 已装模组中被忽略的 BOSS / 高威胁内容盘点

| 来源 | 现状 | 玩家能打什么 / 得什么 |
| --- | --- | --- |
| 万法皆通：星落之庭 | 主世界隐藏浮空岛遗迹 | 附魔书、观星罗盘、星陨石+奥术源质（BOSS 前置全流程） |
| 万法皆通：魔女足迹-村庄 | 平原/针叶林/热带草原/沙漠/雪原 5 群系村庄小屋（[词条](https://www.mcmod.cn/item/938302.html)），主题分别为酿造墨水/锻造/编织/考古/酿造药水 | 各主题战利品 + 旅行日记（探索向，无战斗） |
| 万法皆通：堕天圣堂 | **联动结构，当前不可生成**：需要 Iron's Spellbooks 或 诡厄巫法(Goety) 装其一（[词条](https://www.mcmod.cn/item/939759.html)）。本服两者均未装 | （装 Iron's 后解锁）绯红森林、入魔骑士+收割者刷怪笼×2+远古骑士、地下祭坛堕天圣女酒狐（下界合金剑+噬血邪典装备） |
| 星之魔女酒狐本体 | 末地星途终岸 | 见 A 部分，唯一现役 BOSS |
| Terralith 2.6.2 | 纯世界生成模组，**无 BOSS 实体**；高威胁=危险洞穴群系（Frostfire Caves 等）与 Spires 高塔（原版怪驻守） | 冒险景观，无独立掉落体系 |
| DnT（dungeons-and-taverns 4.4.4） | 结构包，未发现 BOSS 实体（按结构包惯例判断，**待确认**：源码/数据包内无 boss 模组引用） | 战利品箱 loot，含酒馆主题结构 |
| 酒狐佳酿 / FWAG / Promaid | 未发现隐藏敌对内容（**待确认**：以酿造/装饰/女仆附加为主，无 BOSS 记载） | — |

**结论**：本服现役 BOSS 实际只有星之魔女一个，且它已经是「探索→定位→挑战→交易→誓约」的完整内容链；缺口在主世界战斗内容（星落之庭无战斗）与多阶段 BOSS 组合。这与用户「只有一个 BOSS 不够打」的判断一致。

---

## C. 新 BOSS 模组候选（Modrinth API 已核实 1.21.1 + neoforge）

| 模组（链接） | 下载量 | 1.21.1 NeoForge 版本 | jar | 前置 | 判定 |
| --- | --- | --- | --- | --- | --- |
| [Bosses of Mass Destruction Forge](https://modrinth.com/mod/bosses-of-mass-destruction-forge) | 4,745,774 | 1.3.3（2026-07-17） | 1.95MB | Geckolib + Cloth Config + CERBON's API（均轻量，Geckolib 为多模组共用） | **装（首选）** |
| [Mowzie's Mobs](https://modrinth.com/mod/mowzies-mobs) | 8,987,971 | 1.8.2（2026-03-15） | 36MB | Geckolib | **考虑** |
| [Iron's Spells 'n Spellbooks](https://modrinth.com/mod/irons-spells-n-spellbooks) | 6,178,256 | 3.16.4（2026-11-19） | ~13.9MB | Curios API 等（**待确认完整前置清单**） | **装（条件）** |
| [L_Ender's Cataclysm](https://modrinth.com/mod/l_enders-cataclysm) | 19,584,039 | v3.33（2026-09-20） | 73MB | Lionfish-API + Curios API | **不装** |
| [The Graveyard (Fabric/Neoforge)](https://modrinth.com/mod/the-graveyard-fabric) | 5,693,062 | 4.0.1（2026-10-27） | 11MB | Geckolib + VillagersTradingPlus | **考虑（观望）** |
| [Aquamirae](https://modrinth.com/mod/aquamirae) | 11,311,085 | 7.2.13（2026-10-17） | 26MB | Geckolib + Fragmentum | **不装** |
| Bosses'Rise（[线索](https://modrinth.com/mod/bosses-rise)）/ Legendary Monsters（[线索](https://modrinth.com/mod/legendary-monsters)） | 2,724,293 / 8,428,991 | 存在 1.21.1 版本 | 未深查 | 未深查 | 线索存档，暂不评估 |

**逐项理由**
1. **BOMD Forge —— 装**。仅 1.95MB、4 个 BOSS（暗夜巫妖/黑曜石巨像/地狱护手/虚空之花）、主世界+各维度分布，正好补「主世界没有 BOSS」的缺口；与万法皆通同为「魔法施法者 BOSS」调性。暗夜巫妖参考数据（[MC百科](https://www.mcmod.cn/item/775224.html)）：HP 300 亡灵，寒冷群系稀有生成**巫妖塔**，4 个祭坛嵌入灵魂之星召唤；三阶段，血条节点 224/149/74 触发强化攻击（坠星环/四波霜星/9 只幻翼）；脱战 0.2/tick 回血。掉落 1500 经验+古代灵魂×2+随机附魔书×5+骨头+钻石 6-7（仅玩家击杀）。Fabric 原版与 Terralith 有官方联动关系，Forge 分支具体联动内容**待确认**。
2. **Mowzie's Mobs —— 考虑**。质量口碑顶级（8.99M 下载），BOSS（Ferrous Wroughtnaut 等）+精英生物混合；但 36MB 客户端模型资源较重，且部分生物与酒馆 peacefully 主题有摩擦，建议试装观察帧率再定。
3. **Iron's Spells 'n Spellbooks —— 装的条件**：唯一能**点亮堕天圣堂**（万法皆通自带的高威胁结构+堕天圣女酒狐 BOSS）的选项，同时补齐万法皆通的魔法线；本体 13.9MB 不算重。代价：法术战斗平衡改动大、Curios 等前置链加长、客户端内存开销**待确认**（未实测）。建议与 BOMD 二选一先行，稳定后再上。
4. **L_Ender's Cataclysm —— 不装**。下载量最大（19.58M）质量确实高，但 73MB jar、BOSS 数值强度偏「硬核大包」级，与轻量服、车万×酒馆调性冲突，且明显超出星之魔女 600HP 的数值体系。
5. **The Graveyard —— 考虑（观望）**。4.0 由 LithiumPlus 重制，4.0.1（2026-10-27）已针对性修复服务器卡顿（Nameless Hanged 存档重掷交易、Ghoul 生成权重等）；内容含 Lich BOSS+Overrun villages 五变体+腐蚀村民。顾虑：版本线太新（10 月底首发）、GPL-3.0 且 Modrinth 带 ai_content 披露标记（原 Port 时代口碑一般）、 graveyard 暗黑调性与酒馆主题契合度中等。建议再观察 1~2 个大版本。
6. **Aquamirae —— 不装**。海洋海盗主题（Ghost of Captain Cornelia 等）与车万女仆×酒馆酿酒契合度低，虽 11.3M 下载且更新活跃，但不值得为 BOSS 数量牺牲主题统一性。

---

## D. 非 BOSS 的值得装候选（≤6，宁缺毋滥；均已核实 1.21.1+NeoForge）

| 模组 | 下载量 | 作用 | 判定 |
| --- | --- | --- | --- |
| [Neat](https://modrinth.com/mod/neat)（Vazkii） | 10,900,510 | 怪物血条显示，BOSS 战必备体验 | **装**（client_only，零服务器负担） |
| [Corpse](https://modrinth.com/mod/corpse)（henkelmax） | 4,840,238 | 死亡留尸体，物品不散失——末地/BOSS 战容错 | **装**（双端） |
| [Explorer's Compass](https://modrinth.com/mod/explorers-compass) | 12,803,821 | 结构罗盘，找巫妖塔/魔女小屋/星落之庭 | **考虑**（与观星罗盘功能部分重叠，可留给管理员工具定位） |
| [Lootr](https://modrinth.com/mod/lootr) | 24,617,325 | 战利品箱按玩家实例化，多人探索不内卷 | **考虑**（会改变 DnT/魔女足迹战利品体验，需全服共识后再上） |

（Mob Plaques 402,927 下载为 Neat 的备选；VillagersTradingPlus 仅作为 The Graveyard 的前置存在，不单独推荐。）

---

## E. BOSS 收益设计建议（接 FTB Quests 第 13 章 + LC 经济）

1. **任务书（FTB Quests 13 章）**按万法皆通现成流程编排，零新增数据包：
   - 线性链：发现星落之庭 → 取观星罗盘/星陨石 → 合成星芒短剑 → 首杀星之魔女（提交星云核心）→ 合成归星 → 誓约女仆星之魔女魂符（终章大奖励）。
   - 若装 BOMD：追加「寒群系巫妖塔讨伐」（提交古代灵魂）与「虚空之花」支线；若装 Iron's Spellbooks：追加堕天圣堂讨伐（提交堕天圣女掉落物，具体掉落**待确认**）。
2. **LC 战利品回收定价**：星云核心/奥术源质/古代灵魂等设为酒馆回收品（用 LC 物品收购或兑换券），让重复挑战有持续金币收益；BOSS 专属装备（星影长剑等）不设回收价，保持稀缺。
3. **讨伐悬赏（已勘误）**：经核实 LC 2.3.0.6 **无 bounty（悬赏）体系**——jar 内 bounty/bount 条目为 0、common/server 配置无 bounty 字段，原「LC 自带悬赏板」为不实陈述，已删除。改用 FTB Quests 周期重置任务模拟周悬赏：由管理员定期维护任务（提交 BOSS 掉落物兑换 LC 币），属人工运营的目标引导，非模组自动生成的悬赏系统。
4. **activity_rewards 奖励表**：把 BOSS 首杀/誓约/堕天圣堂通关写入活动奖励表，发放限定称号物品或酒馆装饰（掉落物展示框），强化「战利品展示」仪式感。
5. **数值梯度**（若装 BOMD+Iron's）：星之魔女 600HP（末地终局）→ 堕天圣女（主世界高难，前置结构）→ 暗夜巫妖 300HP（主世界入门 BOSS），形成「入门→进阶→终局」三档；Cataclysm 类超标数值模组不引入以保护该梯度。

---

## 主要来源
- [星之魔女酒狐](https://www.mcmod.cn/item/1006007.html) · [星途终岸/观星罗盘](https://www.mcmod.cn/item/1006008.html) · [归星](https://www.mcmod.cn/item/1005572.html) · [星落之庭](https://www.mcmod.cn/item/1005983.html) · [魔女足迹-村庄](https://www.mcmod.cn/item/938302.html) · [堕天圣堂](https://www.mcmod.cn/item/939759.html)
- [暗夜巫妖 (BOMD)](https://www.mcmod.cn/item/775224.html)
- Modrinth API（api.modrinth.com/v2/project/…）逐项核实版本与前置，链接见 C/D 表格。
- 待确认清单：DnT 是否含 BOSS 实体；BOMD Forge 与 Terralith 联动具体内容；Iron's Spellbooks 完整前置与内存开销；The Graveyard 4.0 线稳定性；堕天圣女酒狐掉落表。（原「LC bounty 数据包格式」已核实为不存在，从待确认清单移除。）
