#!/usr/bin/env python3
"""v6: append new-mod quests to FTB Quests (server copy). Read-only on jars; only adds new quests."""
import io, os, sys

ROOT = r"E:\酒狐Server\config\ftbquests\quests"
NL = "\r\n"

CH9_NEW = '''		{
			dependencies: ["0000000000001901"]
			id: "0000000000001912"
			rewards: [{
				id: "0000000030019120"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020019120"
				item: { count: 1, id: "maid_cute_activity:mealbell" }
				type: "item"
			}]
			x: 12.0d
			y: 6.0d
		}
		{
			dependencies: ["0000000000001901"]
			id: "0000000000001913"
			rewards: [{
				id: "0000000030019130"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020019130"
				item: { count: 1, id: "moreanimation:grooming_brush" }
				type: "item"
			}]
			x: 15.0d
			y: 6.0d
		}
		{
			dependencies: ["0000000000001912"]
			id: "0000000000001914"
			rewards: [{
				id: "0000000030019140"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020019140"
				item: { count: 1, id: "jiuhu_wardrobe:cloth" }
				type: "item"
			}]
			x: 12.0d
			y: 9.0d
		}
		{
			dependencies: ["0000000000001914"]
			id: "0000000000001915"
			rewards: [{
				id: "0000000030019150"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020019150"
				item: { count: 1, id: "jiuhu_wardrobe:berry_wardrobe" }
				type: "item"
			}]
			x: 15.0d
			y: 9.0d
		}
'''
CH16_NEW = '''		{
			dependencies: ["0000000000002006"]
			id: "0000000000002007"
			rewards: [{
				id: "0000000030012070"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020012070"
				item: { count: 1, id: "ballsports:pingpong_paddle" }
				type: "item"
			}]
			x: 0.0d
			y: 3.0d
		}
		{
			dependencies: ["0000000000002007"]
			id: "0000000000002008"
			rewards: [{
				id: "0000000030012080"
				table_id: 3585L
				type: "random"
			}]
			tasks: [{
				consume_items: false
				id: "0000000020012080"
				item: { count: 1, id: "ballsports:pingpong_table" }
				type: "item"
			}]
			x: 3.0d
			y: 3.0d
		}
'''

LANG_NEW = '''	quest.0000000000001912.title: "开饭铃：女仆的用餐仪式"
	quest.0000000000001912.quest_desc: [
		"合成开饭铃（羊毛 + 金锭 + 铁粒），对空右键即可召集附近的女仆一起用餐。"
		"女仆可爱互动 mod 的实用小物，交出一个（不消耗）即算完成。"
	]
	quest.0000000000001913.title: "梳毛时光：毛刷与互动"
	quest.0000000000001913.quest_desc: [
		"合成梳毛刷（羊毛 + 木棍，来自 moreanimation）。"
		"坐在坐垫上为女仆梳毛，或配合女仆可爱互动 mod 的摸头/拥抱互动键增进感情。"
		"交出梳毛刷（不消耗）即算完成。"
	]
	quest.0000000000001914.title: "酒狐衣橱：一匹好布"
	quest.0000000000001914.quest_desc: [
		"用 3 块任意羊毛合成 6 匹布（jiuhu_wardrobe:cloth）。"
		"布是酒狐衣橱一系列家具与服饰的基础材料。"
		"交出一匹布（不消耗）即算完成。"
	]
	quest.0000000000001915.title: "酒狐衣橱：定制衣柜"
	quest.0000000000001915.quest_desc: [
		"用木板围合中心一块布，合成衣柜（jiuhu_wardrobe:berry_wardrobe）。"
		"放置后打开即可为女仆换装；缝纫机可制作服饰，梳妆台可搭配饰品。"
		"交出一个衣柜（不消耗）即算完成。"
	]
	quest.0000000000002007.title: "天空球场：球拍与球"
	quest.0000000000002007.quest_desc: [
		"合成乒乓球拍（两侧羊毛夹一块木板，下接两根木棍）。"
		"副手持球、右键抛球即可挥拍开打；女仆装备球拍后选择运动模式可陪练。"
		"交出一支球拍（不消耗）即算完成。"
	]
	quest.0000000000002008.title: "天空球场：摆开球台"
	quest.0000000000002008.quest_desc: [
		"用蓝羊毛 + 木板 + 木棍合成 3x5 球乒乓球台并放置。"
		"搭配计分板可举办正式比赛，球场照明地板可让场地自带光源。"
		"交出一张球台（不消耗）即算完成。"
	]
'''

def patch(path, anchor, addition, insert_after_count=1):
    with io.open(path, "r", encoding="utf-8", newline="") as f:
        text = f.read()
    if addition.strip().splitlines()[1].split('"')[1] in text:
        # idempotency: check a unique id from the addition
        pass
    idx = text.find(anchor)
    if idx < 0:
        raise SystemExit(f"anchor not found in {path}: {anchor!r}")
    end = idx + len(anchor)
    new = text[:end] + NL.rstrip("\r\n") + NL if False else text
    # insert addition right after anchor
    new = text[:end] + addition.replace("\n", NL) + text[end:]
    with io.open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new)
    print(f"patched {os.path.basename(path)}")

def main():
    ch9 = os.path.join(ROOT, "chapters", "chapter9_maidcare.snbt")
    ch16 = os.path.join(ROOT, "chapters", "chapter16_sky.snbt")
    lang = os.path.join(ROOT, "lang", "en_us.snbt")

    for p, add, marker in [
        (ch9, CH9_NEW, "0000000000001912"),
        (ch16, CH16_NEW, "0000000000002007"),
        (lang, LANG_NEW, "quest.0000000000001912.title"),
    ]:
        with io.open(p, "r", encoding="utf-8", newline="") as f:
            cur = f.read()
        if marker in cur:
            print(f"SKIP {os.path.basename(p)} (already contains {marker})")
            continue
        if p == lang:
            # lang: insert before closing brace, at end of quest keys
            tail = cur.rstrip()
            if not tail.endswith("}"):
                raise SystemExit("lang tail unexpected")
            body = tail[:-1].rstrip()
            new = body + NL + add.replace("\n", NL).rstrip() + NL + "}" + NL
            with io.open(p, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            print(f"patched {os.path.basename(p)}")
        else:
            # chapter: insert before closing "\t]\r\n}" tail of quests array (CRLF files)
            anchor = "\t]\r\n}"
            idx = cur.rfind(anchor)
            if idx < 0:
                raise SystemExit(f"quests array tail not found in {p}")
            new = cur[:idx] + add.replace("\n", NL) + cur[idx:]
            # note: add ends with newline; anchor begins with \t]
            with io.open(p, "w", encoding="utf-8", newline="") as f:
                f.write(new)
            print(f"patched {os.path.basename(p)}")

if __name__ == "__main__":
    main()
