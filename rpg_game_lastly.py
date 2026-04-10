from flask import Flask, request, jsonify
import random
import json
import os
import time

app = Flask(__name__)

PLAYER_FILE = "players.json"

# =========================
# 데이터
# =========================

skills = {
    "강타": {"multiplier": 1.5, "mp_cost": 5}
}

skills.update({
    "강타": {"multiplier": 1.5, "mp_cost": 5},
    "회전베기": {"multiplier": 1.9, "mp_cost": 8},
    "필살기": {"multiplier": 2.5, "mp_cost": 15},	

    "황제 강타": {"multiplier": 2.2, "mp_cost": 8},
    "난사": {"multiplier": 2.8, "mp_cost": 10},
    "야수의 송곳니": {"multiplier": 3.0, "mp_cost": 35},
    "대지 분쇄": {"multiplier": 3.8, "mp_cost": 45},
    "화염폭발": {"multiplier": 4.5, "mp_cost": 40},
    "용의 숨결": {"multiplier": 5.5, "mp_cost": 52},
    "멸망의 검": {"multiplier": 7.0, "mp_cost": 60}
})

weapon_stats = {
    # 초반
    "나무검": 2,
    "강철검": 5,
    "고블린 단검": 8,

    # 중반
    "늑대 이빨검": 15,
    "오크 도끼": 25,
    "기사의 장검": 40,

    # 후반
    "화염검": 70,
    "드래곤 슬레이어": 120,
    "고대의 검": 180,

    # 보스 / 전설
    "암살자의 단검": 90,
    "늑대왕의 송곳니검": 180,
    "파괴자의 망치": 250,
    "불꽃 대검": 350,
    "마왕의 대검": 500
}

armor_stats = {
    # 초반
    "가죽갑옷": 20,
    "철갑옷": 80,

    # 중반
    "강화 철갑옷": 120,
    "기사의 갑옷": 180,
    "오크 대장 갑옷": 240,

    # 후반
    "화염 갑옷": 300,
    "드래곤 비늘갑옷": 400,

    # 전설
    "황제의 왕관": 100,
    "용신의 갑옷": 500,
    "마왕의 갑주": 700
}

shop_items = {
    # 소모품
    "포션": 50,
    "대형 포션": 150,
    "마나 포션": 120,

    # 초반 장비
    "나무검": 100,
    "강철검": 300,
    "가죽갑옷": 150,
    "철갑옷": 400,

    # 중반 장비
    "기사의 장검": 1200,
    "강화 철갑옷": 1500,
    "오크 도끼": 1800,

    # 후반 장비
    "화염검": 4000,
    "드래곤 비늘갑옷": 5000,
}

hidden_shop = {
    "암살자의 단검": 15000,
    "늑대왕의 송곳니검": 25000,
    "파괴자의 망치": 40000,
    "불꽃 대검": 70000,
    "용신의 갑옷": 90000,
    "마왕의 대검": 150000
}

region_monsters = {
    "초원": ["슬라임", "고블린"],
    "동굴입구": ["고블린", "늑대전사"],
    "어두운 숲": ["늑대전사", "오크정찰병"],
    "오크요새": ["오크", "오크전사"],
    "화산지대": ["불꽃정령", "새끼드래곤"],
    "용의둥지": ["새끼드래곤", "고대용"],
    "심연": ["마계기사", "마왕의 하수인"]
}

region_levels = {
    "초원": 1,
    "동굴입구": 3,
    "어두운 숲": 5,
    "오크요새": 8,
    "화산지대": 12,
    "용의둥지": 16,
    "심연": 20
}

monsters = {
    "슬라임": {"hp": 20, "damage": 4, "exp": 15, "gold": 20},
    "고블린": {"hp": 70, "damage": 6, "exp": 50, "gold": 50},
    "늑대전사": {"hp": 180, "damage": 18, "exp": 120, "gold": 130},
    "오크정찰병": {"hp": 300, "damage": 30, "exp": 220, "gold": 250},
    "오크": {"hp": 600, "damage": 55, "exp": 400, "gold": 500},
    "오크전사": {"hp": 900, "damage": 75, "exp": 650, "gold": 700},
    "불꽃정령": {"hp": 1200, "damage": 100, "exp": 900, "gold": 1000},
    "새끼드래곤": {"hp": 1800, "damage": 140, "exp": 1400, "gold": 1500},
    "고대용": {"hp": 2500, "damage": 180, "exp": 2000, "gold": 2200},
    "마계기사": {"hp": 3000, "damage": 220, "exp": 2500, "gold": 3000},
    "마왕의 하수인": {"hp": 3800, "damage": 280, "exp": 3500, "gold": 4000}
}

drop_tables = {
    "슬라임": [("나무검", 5)],
    "고블린": [("고블린 단검", 8)],
    "늑대전사": [("늑대 이빨검", 10)],
    "오크정찰병": [("오크 도끼", 12)],
    "오크전사": [("기사의 장검", 8)],
    "불꽃정령": [("화염검", 5)],
    "새끼드래곤": [("드래곤 슬레이어", 3)],
    "고대용": [("고대의 검", 2)]
}

hidden_boss = {
    "초원": {"name": "슬라임 황제", "hp": 800, "damage": 60, "exp": 500, "gold": 700},
    "동굴입구": {"name": "고블린 대장", "hp": 1200, "damage": 90, "exp": 700, "gold": 900},
    "어두운 숲": {"name": "늑대왕", "hp": 1500, "damage": 120, "exp": 1000, "gold": 1200},
    "오크요새": {"name": "오크 대군주", "hp": 2500, "damage": 180, "exp": 1500, "gold": 1800},
    "화산지대": {"name": "불꽃마룡", "hp": 4000, "damage": 250, "exp": 2500, "gold": 3000},
    "용의둥지": {"name": "고대 드래곤", "hp": 6000, "damage": 350, "exp": 4000, "gold": 5000},
    "심연": {"name": "마왕", "hp": 10000, "damage": 500, "exp": 10000, "gold": 10000}
}

boss_skills = {
    "슬라임 황제": {
        "name": "점액 폭발",
        "chance": 15,
        "multiplier": 1.5
    },
    "고블린 대장": {
        "name": "연속 찌르기",
        "chance": 20,
        "multiplier": 1.8
    },
    "늑대왕": {
        "name": "광란의 송곳니",
        "chance": 25,
        "multiplier": 2.0
    },
    "오크 대군주": {
        "name": "대지 강타",
        "chance": 30,
        "multiplier": 2.3
    },
    "불꽃마룡": {
        "name": "화염 폭풍",
        "chance": 35,
        "multiplier": 2.8
    },
    "고대 드래곤": {
        "name": "멸룡 브레스",
        "chance": 30,
        "multiplier": 3.2
    },
    "마왕": {
        "name": "종말의 일격",
        "chance": 30,
        "multiplier": 4.0
    }
}

hidden_boss_skills = {
    "슬라임 황제": "황제 강타",
    "고블린 대장": "난사",
    "늑대왕": "야수의 송곳니",
    "오크 대군주": "대지 분쇄",
    "불꽃마룡": "화염폭발",
    "고대 드래곤": "용의 숨결",
    "마왕": "멸망의 검"
}

legendary_drops = {
    "슬라임 황제": "황제의 왕관",
    "고블린 대장": "암살자의 단검",
    "늑대왕": "늑대왕의 송곳니검",
    "오크 대군주": "파괴자의 망치",
    "불꽃마룡": "불꽃 대검",
    "고대 드래곤": "용신의 갑옷",
    "마왕": "마왕의 대검"
}

legendary_armor_drops = {
    "슬라임 황제": "황제의 왕관",
    "고블린 대장": "암살자의 망토",
    "늑대왕": "야수의 가죽갑옷",
    "오크 대군주": "파괴자의 갑주",
    "불꽃마룡": "화염룡의 갑옷",
    "고대 드래곤": "용신의 갑옷",
    "마왕": "마왕의 갑주"
}

item_synergy = {
    "늑대왕의 송곳니검": {"skill": "야수의 송곳니", "bonus": 1.5}
}

raid = {"hp": 5000, "max_hp": 5000, "damage": 200}

# =========================
# 저장
# =========================
def load_players():
    if os.path.exists(PLAYER_FILE):
        with open(PLAYER_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_players():
    with open(PLAYER_FILE, "w", encoding="utf-8") as f:
        json.dump(players, f, ensure_ascii=False, indent=2)

# =========================
# 플레이어
# =========================
def default_player():
    return {
        "hp": 30,
        "max_hp": 30,
        "mp": 30,
        "max_mp": 30,
        "attack": 5,
        "level": 1,
        "exp": 0,
        "gold": 100,
        "potions": 2,
        "inventory": {},
        "weapon": "없음",
        "armor": "없음",
        "skills": ["강타"],
        "region": "초원",
        "enhance": 0,
        "is_dead": False,
        "dead_until": 0,
        "crit_rate": 20
    }

players = load_players()

# =========================
# 공용 함수
# =========================
def get_player(uid):
    if uid not in players:
        players[uid] = default_player()
    return players[uid]

def add_item(player, item):
    player["inventory"][item] = player["inventory"].get(item, 0) + 1

def drop_item(player, monster_name):
    drops = []

    for item, chance in drop_tables.get(monster_name, []):
        if random.randint(1, 100) <= chance:
            add_item(player, item)
            drops.append(item)

    return drops

def level_up(player):
    msg = ""
    while player["exp"] >= player["level"] * 50:
        need = player["level"] * 50
        player["exp"] -= need
        player["level"] += 1
        player["attack"] += 5
        player["max_hp"] += 10
        player["max_mp"] += 5
        player["hp"] = player["max_hp"]
        player["mp"] = player["max_mp"]
        if player["level"] == 10 and "회전베기" not in player["skills"]:
            player["skills"].append("회전베기")
        if player["level"] == 20 and "필살기" not in player["skills"]:
            player["skills"].append("필살기")
        msg += f"\n🎉 레벨업! Lv.{player['level']} (남은 EXP {player['exp']})"
    return msg


def check_death(player):
    if player["hp"] <= 0:
        player["hp"] = 0
        player["is_dead"] = True
        player["dead_until"] = time.time() + 60
        return True
    return False

# =========================
# 메인
# =========================
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(force=True)
    user_input = data.get("userRequest", {}).get("utterance", "").strip()
    uid = data.get("userRequest", {}).get("user", {}).get("id", "guest")

    player = get_player(uid)

    # 사망 체크
    if player["is_dead"]:
        if user_input == "부활":
            now = time.time()
            if now >= player["dead_until"]:
                player["is_dead"] = False
                player["hp"] = player["max_hp"]
                reply = f"✨ 부활 완료! HP {player['hp']}/{player['max_hp']}"
            else:
                remain = int(player["dead_until"] - now)
                reply = f"💀 {remain}초 후 부활 가능"
            save_players()
            return jsonify({"version": "2.0", "template": {"outputs": [{"simpleText": {"text": reply}}]}})
        else:
            remain = max(0, int(player["dead_until"] - time.time()))
            reply = f"💀 사망 상태 ({remain}초 남음)\n부활 입력"
            return jsonify({"version": "2.0", "template": {"outputs": [{"simpleText": {"text": reply}}]}})
    # 룰 / 도움말
    if user_input in ["룰", "도움말"]:
        reply = (
            "🎮 명령어 목록\n"
            "룰 / 도움말\n"
            "상태 / 배낭 / 포션\n"
            "이동 [지역] / 탐험 / 지역\n"
            "공격 / 강공격 / 스킬 [이름]\n"
            "상점 / 구매 [아이템] / 판매 [아이템]\n"
            "장착 [아이템] / 강화\n"
            "레이드 / 부활"
        )


    # 상태
    elif user_input == "상태":
        need_exp = player["level"] * 50
        reply = (
            f"Lv.{player['level']}\n"
            f"HP {player['hp']}/{player['max_hp']}\n"
            f"MP {player['mp']}/{player['max_mp']}\n"
            f"ATK {player['attack']}\n"
            f"골드 {player['gold']}\n"
            f"EXP {player['exp']}/{need_exp}\n"
            f"무기 {player['weapon']}\n"
            f"방어구 {player['armor']}\n"
            f"스킬 {', '.join(player['skills'])}"
        )

    elif user_input == "배낭":
        reply = str(player["inventory"]) if player["inventory"] else "비어있음"

#이동
    elif user_input.startswith("이동 "):
        region = user_input.replace("이동 ", "").strip()

        if region not in region:
           reply = "❌ 없는 지역"
        else:
            need_level = region_levels.get(region, 1)

            if player["level"] < need_level:
                reply = (
                    f"🚫 {region} 입장 불가\n"
                    f"필요 레벨: Lv.{need_level}\n"
                    f"현재 레벨: Lv.{player['level']}"
                )
            else:
                player["region"] = region
                reply = (
                    f"🌍 {region} 이동 완료\n"
                    f"추천 레벨: Lv.{need_level}+"
                )

    elif user_input == "지역":
        reply = (
            "🗺️ 지역 목록\n"
            "초원 Lv.1\n"
            "동굴입구 Lv.3\n"
            "어두운 숲 Lv.5\n"
            "오크요새 Lv.8\n"
            "화산지대 Lv.12\n"
            "용의둥지 Lv.16\n"
            "심연 Lv.20"
        )

    elif user_input == "탐험":
        event = random.randint(1, 100)

        # 몬스터 등장 (60%)
        if event <= 60:
            # 5% 확률 히든보스
            if random.randint(1, 100) <= 5:
                monster = hidden_boss.copy()
                monster["name"] = hidden_boss["name"]
                reply = (
                    f"🌑 히든보스 {monster['name']} 등장!\n"
                    f"HP {monster['hp']}\n"
                    f"공격 / 스킬"
                )
            else:
                current_region = player.get("region", "초원")

                monster_name = random.choice(
                    region_monsters.get(current_region, ["슬라임"])
                )
                monster = monsters[monster_name].copy()
                monster["name"] = monster_name

                reply = (
                    f"🌲 탐험 중 {monster['name']} 등장!\n"
                    f"HP {monster['hp']}\n"
                    f"공격 / 스킬"
                )

            player["current_monster"] = monster

        # 보물 (25%)
        elif event <= 85:
            gold_found = random.randint(50, 300)
            player["gold"] += gold_found

            reply = (
                f"💰 보물상자 발견!\n"
                f"+{gold_found} 골드\n"
                f"현재 골드 {player['gold']}"
            )

        # 함정 (15%)
        else:
            trap_damage = random.randint(10, 30)
            player["hp"] -= trap_damage

            if player["hp"] <= 0:
                player["hp"] = 0
                player["is_dead"] = True
                player["dead_until"] = time.time() + 60
                reply = "☠️ 함정에 걸려 사망\n1분 후 부활"
            else:
                reply = (
                    f"🪤 함정 발동!\n"
                    f"-{trap_damage} HP\n"
                    f"현재 HP {player['hp']}/{player['max_hp']}"
                )
    # 공격
    elif user_input == "공격":
        skill_msg = ""

        if "current_monster" not in player:
            reply = "먼저 몬스터 선택"
        else:
            monster = player["current_monster"]

            dmg = player["attack"]
            crit = ""

            if random.randint(1, 100) <= player["crit_rate"]:
                dmg *= 2
                crit = " 💥치명타!"

            # 몬스터 공격
            monster["hp"] = max(0, monster["hp"] - dmg)

            # 몬스터 처치
            if monster["hp"] == 0:
                drops = drop_item(player, monster["name"])
                drop_msg = ", ".join(drops) if drops else "없음"

                player["gold"] += monster["gold"]
                player["exp"] += monster["exp"]

                level_msg = level_up(player)

                reply = (
                    f"⚔️ {dmg} 데미지{crit}\n"
                    f"🎉 {monster['name']} 처치!\n"
                    f"+{monster['gold']} 골드\n"
                    f"+{monster['exp']} 경험치\n"
                    f"🎁 드랍: {drop_msg}"
                    f"{level_msg}"
                )

                del player["current_monster"]

            # 몬스터 반격
            else:
                counter_damage = monster["damage"]

                if monster["name"] in boss_skills:
                    for skill in boss_skills[monster["name"]]:
                        if random.randint(1, 100) <= skill["chance"]:
                            counter_damage = skill["damage"]
                            skill_msg = f"\n👹 보스 스킬 발동: {skill['name']}!"
                            break

                player["hp"] = max(0, player["hp"] - counter_damage)

                # 플레이어 사망
                if player["hp"] == 0:
                    player["is_dead"] = True
                    player["dead_until"] = time.time() + 60

                    reply = (
                        f"⚔️ {dmg} 데미지{crit}\n"
                        f"💀 {monster['name']}의 반격!\n"
                        f"당신은 사망했습니다.\n"
                        f"1분 후 부활"
                    )
                else:
                    reply = (
                        f"⚔️ {dmg} 데미지{crit}\n"
                        f"👹 적 HP {monster['hp']}\n"
                        f"❤️ 내 HP {player['hp']}/{player['max_hp']}"
                        f"{skill_msg}"
                    )

    elif user_input.startswith("스킬 "):
        skill = user_input.replace("스킬 ", "")
        if skill not in player["skills"]:
            reply = f"없는 스킬\n사용 가능: {', '.join(player['skills'])}"
        else:
            monster = player.get("current_monster")
            if not monster:
                reply = f"전투 중 아님\n사용 가능: {', '.join(player['skills'])}"
            else:
                cost = skills[skill]["mp_cost"]
                if player["mp"] < cost:
                    reply = f"MP 부족 ({player['mp']}/{cost})"
                else:
                    player["mp"] -= cost
                    mult = skills[skill]["multiplier"]
                    if player["weapon"] in item_synergy:
                        syn = item_synergy[player["weapon"]]
                        if syn["skill"] == skill:
                            mult *= syn["bonus"]
                    damage = int(player["attack"] * mult)
                    monster["hp"] -= damage

                    if monster["hp"] <= 0:
                        player["exp"] += monster["exp"]
                        player["gold"] += monster["gold"]
                        reply = f"✨ {skill}! {damage} 데미지\n처치" + level_up(player)
                        del player["current_monster"]
                    else:
                        player["hp"] -= monster["damage"]
                        if check_death(player):
                            reply = "💀 스킬 사용 후 사망"
                        else:
                            reply = (
                                f"✨ {skill}! {damage} 데미지\n"
                                f"적 HP {monster['hp']}\n"
                                f"내 HP {player['hp']}/{player['max_hp']}\n"
                                f"남은 MP {player['mp']}/{player['max_mp']}"
                            )
    elif user_input == "스킬":
        skill_list = "\n".join([f"⚔️ {s}" for s in player["skills"]])
        reply = f"✨ 사용 가능한 스킬\n{skill_list}"

    elif user_input == "포션":
        if player["inventory"].get("포션", 0) > 0:
            player["inventory"]["포션"] -= 1
            player["hp"] = min(player["hp"] + 20, player["max_hp"])

            reply = f"🧪 포션 사용!\nHP {player['hp']}/{player['max_hp']}"
        else:
            reply = "🧪 포션 없음"

    elif user_input == "마나 포션":
        if player["inventory"].get("마나 포션", 0) > 0:
            player["inventory"]["마나 포션"] -= 1
            player["mp"] = min(player["mp"] + 30, player["max_mp"])
            reply = f"🔷 MP 회복 {player['mp']}/{player['max_mp']}"
        else:
            reply = "마나 포션 없음"

    elif user_input == "대형 포션":
        if player["inventory"].get("대형 포션", 0) > 0:
            player["inventory"]["대형 포션"] -= 1
            player["hp"] = min(player["hp"] + 80, player["max_hp"])
            reply = f"🧪 대량 회복 HP {player['hp']}/{player['max_hp']}"
        else:
            reply = "대형 포션 없음"

    elif user_input == "상점":
        if random.randint(1, 100) <= 5:
            player["hidden_shop_open"] = True
            reply = (
                "🌑 히든 상점 등장!\n"
                "암살자의 단검 15000\n"
                "늑대왕의 송곳니검 25000\n"
                "파괴자의 망치 40000\n"
                "불꽃 대검 70000\n"
                "용신의 갑옷 90000\n"
                "마왕의 대검 150000"
            )
        else:
            player["hidden_shop_open"] = False
            reply = (
                 "🛒 일반 상점\n"
                 "포션 50\n"
                 "대형 포션 150\n"
                 "마나 포션 120\n"
                 "\n"
                 "나무검 100\n"
                 "강철검 300\n"
                 "가죽갑옷 150\n"
                 "철갑옷 400\n"
                 "\n"
                 "기사의 장검 1200\n"
                 "강화 철갑옷 1500\n"
                 "오크 도끼 1800\n"
                 "\n"
                 "화염검 4000\n"
                 "드래곤 비늘갑옷 5000"
            )
    elif user_input.startswith("구매 "):
        item = user_input.replace("구매 ", "").strip()

        if player.get("hidden_shop_open", False) and item in hidden_shop:
            price = hidden_shop[item]
        elif item in shop_items:
            price = shop_items[item]
        else:
            reply = "❌ 없는 아이템"
            price = None

        if price is not None:
            if player["gold"] >= price:
                player["gold"] -= price

                if "포션" in item:
                    player["inventory"][item] = player["inventory"].get(item, 0) + 1
                else:
                    add_item(player, item)

                reply = f"🛒 {item} 구매 완료!\n남은 골드 {player['gold']}"
            else:
                reply = "💰 골드 부족"

    elif user_input.startswith("판매 "):
        item = user_input.replace("판매 ", "")
        if player["inventory"].get(item, 0) > 0:
            player["inventory"][item] -= 1
            if player["inventory"][item] == 0:
                del player["inventory"][item]
            player["gold"] += sell_prices.get(item, 0)
            reply = f"💰 {item} 판매 완료"
        else:
            reply = "아이템 없음"

    elif user_input.startswith("장착 "):
        item = user_input.replace("장착 ", "")
        if item in weapon_stats:
            old = player["weapon"]
            if old in weapon_stats:
                player["attack"] -= weapon_stats[old]
            player["attack"] += weapon_stats[item]
            player["weapon"] = item
            reply = f"🗡️ {item} 장착"
        elif item in armor_stats:
            old = player["armor"]
            if old in armor_stats:
                player["max_hp"] -= armor_stats[old]
            player["max_hp"] += armor_stats[item]
            player["hp"] = min(player["hp"], player["max_hp"])
            player["armor"] = item
            reply = f"🛡️ {item} 장착"
        else:
            reply = "장착 불가"

    elif user_input == "강화":
        chance = max(15, 60 - player["enhance"] * 5)
        if random.randint(1, 100) <= chance:
            player["attack"] += 3
            player["enhance"] += 1
            reply = f"🔨 강화 성공 +{player['enhance']}"
        else:
            reply = "💥 강화 실패"

    elif user_input == "레이드":
        raid["hp"] -= player["attack"]
        player["hp"] -= raid["damage"]
        if raid["hp"] <= 0:
            raid["hp"] = raid["max_hp"]
            player["gold"] += 10000
            player["exp"] += 500
            reply = "👑 레이드 클리어" + level_up(player)
        elif check_death(player):
            reply = "💀 레이드 사망"
        else:
            reply = f"👑 보스 HP {raid['hp']}\n내 HP {player['hp']}/{player['max_hp']}"

    else:
        reply = "명령어 확인"

    save_players()
    return jsonify({"version": "2.0", "template": {"outputs": [{"simpleText": {"text": reply}}]}})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
