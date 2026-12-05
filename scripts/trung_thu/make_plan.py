"""Staging for "Đêm Trung Thu" -> bounce/clips/trung_thu/plan.json   (python scripts/trung_thu/make_plan.py)

Sets: trung_thu (the lantern plaza at night, big moon), cung_trang (on the moon: banyan tree, rock seat, Earth),
bedroom / driveway (Sú's home). Props: den_ong_sao(_tat), den_long(_cu), den_troi, tia_sang (render/proplib.py).
48 fps (the user finds 24 fps choppy).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "trung_thu")
TT, CT, ROOM, HOME = "trung_thu", "cung_trang", "bedroom", "driveway"
TREE = {"name": "cây đa", "pos": [-8, -10, 0], "size": [16, 16, 15]}


def M(on, at=0, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


def H(who, item, at=0, until=None, **kw):
    d = {"who": who, "do": "hold", "item": item, "at": at}
    if until is not None:
        d["until"] = until
    d.update(kw)
    return d


def F(who, face, at=0):
    return {"who": who, "do": "face", "face": face, "at": at}


def fall_lantern(x, y, t0, t1, prop="den_ong_sao", name="đèn", z0=3.6, **kw):
    """A lantern dropping from a hand at (x, y, z0) to the floor, lying on its side."""
    d = {"prop": prop, "name": name, "pos": [x, y, 0], "show": t0,
         "path": [[0, x, y, 0, z0, 0], [t0, x, y, 0, z0, 0], [t1, x + 0.6, y + 0.8, 25, 0.05, 80]]}
    d.update(kw)
    return d


def lying(x, y, prop="den_ong_sao_tat", name="đèn", **kw):
    d = {"prop": prop, "name": name, "pos": [x + 0.6, y + 0.8, 0.05],
         "path": [[0, x + 0.6, y + 0.8, 25, 0.05, 80]]}
    d.update(kw)
    return d


def sky_lantern(x, y, t0, t1, z0=0.0, z1=30.0, name="đèn trời", **kw):
    d = {"prop": "den_troi", "name": name, "pos": [x, y, z0],
         "path": [[0, x, y, 0, z0], [t0, x, y, 0, z0], [t1, x + 1.5, y - 3, 30, z1]]}
    d.update(kw)
    return d


B = []


def beat(text, set_, **kw):
    b = {"text": text, "set": set_, "life": [0, 0]}
    b.update(kw)
    B.append(b)


KIDS = {"bi": [-7.0, -3.5, -20], "mit": [6.5, -3.0, 20]}

# 0 hook: a boy's lantern slips, his feet leave the ground
beat("Ở thị trấn này, đêm Trung Thu,", TT,
     place={"tun": [-2.5, -4.0, -32], **KIDS},
     props=[fall_lantern(0.4, 0.4, "w2", "w2+0.45")],
     do=[{"who": "tun", "do": "run", "to": [0.0, 0.0], "at": 0}, H("tun", "den_ong_sao", 0, "w2"),
         F("tun", "joy", 0), F("tun", "terror", "w3"),
         {"who": "tun", "do": "fly", "h": 2.5, "dur": 1.0, "at": "w3"},
         H("bi", "den_long"), H("mit", "den_long"), F("bi", "shock", "w4"), F("mit", "shock", "w4")],
     sfx=[["ui_drop", "w2+0.45", 0.5]],
     shots=[M("tun", 0, "medium", "chest", 10, follow=True), M("tun", "w3", "wide", "ground", 0)])
# 1 ...is pulled up to the moon forever
beat("đứa trẻ nào làm mất đèn lồng, sẽ bị kéo lên cung trăng mãi mãi.", TT,
     place={"tun": [0.0, 0.0, 0], **KIDS}, flying={"tun": 2.5},
     props=[lying(0.4, 0.4)],
     do=[F("tun", "scream", 0), {"who": "tun", "do": "fly", "h": 40, "dur": 3.2, "at": "w7"},
         H("bi", "den_long"), H("mit", "den_long"), F("bi", "terror", 0), F("mit", "scream", "w8"),
         {"who": "bi", "do": "look", "nod": -30, "at": "w8"}, {"who": "mit", "do": "look", "nod": -30, "at": "w8"}],
     sfx=[["whoosh", "w7", 0.6]],
     shots=[M(["tun", "prop:đèn"], 0, "medium", "chest", -15), M(["bi", "mit"], "w7", "wide", "ground", 0, world_az=True)])
# 2 so kids grip their lanterns like their mother's hand
beat("Vì vậy, trẻ con nắm chặt đèn lồng, như nắm chặt tay mẹ.", TT,
     place={"mit": [1.2, 0.0, 0], "me_hoa": [-1.2, -0.3, 0], "bi": [-5.5, -1.5, 25], "khoa": [5.5, -2.0, -25]},
     contacts=[["mit", "me_hoa", 0, "end"]],
     do=[H("mit", "den_long"), H("bi", "den_long"), H("khoa", "den_ong_sao"),
         F("mit", "worried", 0), F("bi", "worried", 0), F("khoa", "worried", 0), F("me_hoa", "worried", 0),
         {"who": "me_hoa", "do": "pose", "pose": {"rarm.swing": 25, "rarm.raise": 18}, "at": "w7"},
         {"who": "mit", "do": "look", "turn": 25, "at": "w8"}],
     shots=[M(["bi", "khoa"], 0, "wide", "chest", 0), M("mit", "w3", "medium", "chest", 10),
            M(["mit", "me_hoa"], "w8", "medium", "chest", 0)])
# 3 grandma told me a secret
beat("Bà tôi kể một bí mật.", ROOM,
     place={"ba": [-5.0, -2.0, -90], "su": [-2.8, 0.8, -50]},
     do=[{"who": "ba", "do": "sit", "on": "bed", "at": 0, "face": "smug"}, F("su", "sus", 0),
         {"who": "ba", "do": "look", "turn": 20, "at": "w3"}],
     shots=[M(["ba", "su"], 0, "medium", "chest", 0), M("ba", "w3", "close", "chest", 10)])
# 4 light a lantern for the one pulled away... (grandma's voice)
beat("Nếu thắp đèn cho người bị kéo đi,", TT,
     place={"bi": [-1.6, 0.0, 15], "thao": [1.6, 0.0, -15]}, flying={"bi": 4.0},
     do=[F("bi", "terror", 0), H("thao", "den_long", "w1"), F("thao", "worried", 0),
         {"who": "thao", "do": "pose", "pose": {"rarm.swing": 120, "rarm.raise": -6}, "at": "w1", "keep": True}],
     sfx=[["sparkle", "w1", 0.5]],
     shots=[M(["bi", "thao"], 0, "medium", "ground", 0, world_az=True), M(["thao", "bi"], "w1", "medium", "ground", 0, world_az=True)])
# 5 ...you can bring them back
beat("mình có thể kéo người đó trở về.", TT,
     place={"bi": [-1.6, 0.0, 15], "thao": [1.6, 0.0, -15]}, flying={"bi": 4.0},
     do=[H("thao", "den_long"), {"who": "bi", "do": "land", "dur": 1.0, "at": "w2"}, F("bi", "joy", "w5"),
         F("thao", "joy", "w5"), {"who": "bi", "do": "hug", "to": "thao", "at": "w6"}],
     shots=[M(["bi", "thao"], 0, "medium", "ground", 0, world_az=True), M(["bi", "thao"], "w5", "medium", "chest", 0)])
# 6 but only before the moon is at its highest
beat("Nhưng phải trước khi trăng lên cao nhất.", ROOM,
     place={"ba": [-5.0, -2.0, -90], "su": [-1.8, 1.6, -50]},
     do=[{"who": "ba", "do": "sit", "on": "bed", "at": 0, "face": "worried"},
         {"who": "ba", "do": "pose", "pose": {"rarm.swing": 150, "rarm.raise": -10}, "at": "w3"}, F("su", "worried", "w4")],
     shots=[M("ba", 0, "medium", "chest", 15), M("su", "w4", "close", "chest", -10)])
# 7 I'm Sú
beat("Tôi là Sú.", TT,
     place={"su": [0.0, 0.0, 0], "bi": [-6, -3, 20], "mit": [6, -3, -20]},
     do=[{"who": "su", "do": "wave", "at": 0, "face": "grin"}, H("bi", "den_long"), H("mit", "den_long")],
     shots=[M("su", 0, "medium", "chest", 10)])
# 8 my little sister is Na
beat("Em gái tôi tên là Na.", TT,
     place={"su": [-2.4, 0.0, 15], "na": [2.2, 0.4, -15]},
     do=[F("su", "happy", 0), {"who": "na", "do": "wave", "at": "w4", "face": "joy"},
         {"who": "su", "do": "point", "xy": [2.2, 0.4], "at": "w1"}],
     shots=[M(["su", "na"], 0, "medium", "chest", 0), M("na", "w4", "close", "chest", -10)])
# 9 this year Na got a red star lantern
beat("Năm nay, Na được một chiếc đèn ông sao màu đỏ.", TT,
     place={"me_hoa": [-2.6, -1.0, 25], "na": [1.4, 0.4, -10], "su": [5.2, 1.0, -30]},
     do=[{"who": "me_hoa", "do": "pose", "pose": "hold_forward", "at": "w2", "face": "happy"},
         H("na", "den_ong_sao", "w4"), F("na", "love", "w5"), F("su", "happy", 0)],
     sfx=[["sparkle", "w4", 0.5]],
     shots=[M(["me_hoa", "na"], 0, "wide", "chest", 0, world_az=True), M("na", "w5", "medium", "chest", 0)])
# 10 she was so happy
beat("Em vui lắm.", TT,
     place={"na": [0.0, 0.0, 0]},
     do=[H("na", "den_ong_sao"), F("na", "joy", 0), {"who": "na", "do": "hop", "at": 0.1},
         {"who": "na", "do": "hop", "at": "w2"}],
     shots=[M("na", 0, "medium", "chest", 10)])
# 11 the lantern parade crosses the square
beat("Đoàn rước đèn đi qua quảng trường.", TT,
     place={"khoa": [-3.0, -4.0, 0], "thao": [3.0, -4.0, 0], "na": [-3.0, -8.5, 0], "su": [3.0, -8.5, 0],
            "bi": [-3.0, -13.0, 0], "mit": [3.0, -13.0, 0]},
     do=[H("khoa", "den_ong_sao"), H("thao", "den_long"), H("na", "den_ong_sao"), H("bi", "den_long"),
         H("mit", "den_long"), F("na", "joy", 0), F("thao", "happy", 0), F("bi", "grin", 0)] +
        [{"who": w, "do": "walk", "to": [x, y + 6.0], "at": 0}
         for w, (x, y) in (("khoa", (-3, -4)), ("thao", (3, -4)), ("na", (-3, -8.5)), ("su", (3, -8.5)),
                           ("bi", (-3, -13)), ("mit", (3, -13)))],
     shots=[M(["khoa", "thao", "bi", "mit"], 0, "wide", "high", 0, world_az=True),
            M("na", "w4", "medium", "chest", 10, follow=True)])
# 12 suddenly a gust of wind
beat("Bỗng một cơn gió thổi tới.", TT,
     place={"na": [0.0, 0.0, 0], "su": [-4.0, 1.0, 20], "bi": [4.8, -1.5, -20]},
     do=[H("na", "den_ong_sao"), H("bi", "den_long"), F("na", "shock", "w3"), F("su", "shock", "w3"),
         {"who": "su", "do": "pose", "pose": "cover", "at": "w3"}, {"who": "bi", "do": "pose", "pose": "cover", "at": "w3"},
         {"who": "na", "do": "look", "turn": -25, "at": "w3"}],
     sfx=[["whoosh", "w2", 0.9], ["whoosh", "w4", 0.7]],
     shots=[M("na", 0, "medium", "chest", 10), M(["su", "na"], "w3", "wide", "chest", -10)])
# 13 Na's lantern falls to the ground
beat("Đèn của Na rơi xuống đất.", TT,
     place={"na": [0.0, 0.0, 0]},
     props=[fall_lantern(0.4, 0.4, "w3", "w4+0.1")],
     do=[H("na", "den_ong_sao", 0, "w3"), F("na", "shock", "w3")],
     sfx=[["ui_drop", "w4+0.1", 0.6]],
     shots=[M("na", 0, "medium", "chest", 0), M(["na", "prop:đèn"], "w4", "medium", "ground", 15)])
# 14 the candle goes out
beat("Ngọn nến tắt phụt.", TT,
     place={"na": [0.0, 0.0, 0]},
     props=[lying(0.4, 0.4, "den_ong_sao", "đèn", hide="w3"), lying(0.4, 0.4, show="w3")],
     frames=[{"name": "đèn tắt", "pos": [1.4, 1.8, 0], "size": [3.5, 3.5, 1.0]}],
     do=[F("na", "terror", "w3")],
     sfx=[["ui_pop", "w3", 0.5]],
     shots=[M("prop:đèn tắt", 0, "medium", "high", 0, world_az=True), M("na", "w3+0.3", "close", "chest", 0)])
# 15 Na's feet slowly leave the ground
beat("Chân Na từ từ rời khỏi mặt đất.", TT,
     place={"na": [0.0, 0.0, 0]}, props=[lying(0.4, 0.4)],
     do=[F("na", "terror", 0), {"who": "na", "do": "fly", "h": 2.2, "dur": 1.4, "at": "w2"}],
     shots=[M("na", 0, "wide", "ground", 0), M("na", "w5", "wide", "chest", 10)])
# 16 I grab her hand
beat("Tôi chụp lấy tay em.", TT,
     place={"na": [0.0, 0.0, 0], "su": [-5.0, -1.2, -100]}, flying={"na": 2.2}, props=[lying(0.4, 0.4)],
     contacts=[["su", "na", "w1", "end"]],
     do=[{"who": "su", "do": "run", "to": [-1.9, 0.4], "at": 0, "face": "terror"},
         {"who": "su", "do": "pose", "pose": {"rarm.swing": 165, "rarm.raise": -20}, "at": "w2", "keep": True},
         {"who": "na", "do": "pose", "pose": {"larm.swing": 160, "larm.raise": -20}, "at": "w2", "keep": True},
         {"who": "na", "do": "fly", "h": 4.0, "dur": 0.8, "at": "w3"}, F("na", "scream", "w2")],
     shots=[M(["su", "na"], 0, "wide", "chest", 0, world_az=True), M(["su", "na"], "w2", "medium", "chest", 0, world_az=True)])
# 17 but too late
beat("Nhưng không kịp.", TT,
     place={"na": [0.0, 0.0, 0], "su": [-1.9, 0.4, 20]}, flying={"na": 4.0}, props=[lying(0.4, 0.4)],
     contacts=[["su", "na", 0, "end"]],
     do=[{"who": "su", "do": "pose", "pose": {"rarm.swing": 165, "rarm.raise": -20}, "at": 0, "keep": True},
         F("su", "cry", "w1"), {"who": "na", "do": "fly", "h": 9.0, "dur": 0.9, "at": 0}, F("na", "scream", 0)],
     shots=[M("su", 0, "medium", "ground", 15)])
# 18 Na flies up, smaller and smaller...
beat("Na bay lên cao, nhỏ dần,", TT,
     place={"na": [0.0, -3.0, 0], "su": [-1.9, 0.6, 40]}, flying={"na": 5.0}, props=[lying(0.4, 0.4)],
     do=[{"who": "na", "do": "fly", "h": 45.0, "dur": 3.0, "at": "w1"}, F("na", "scream", 0), F("su", "cry", 0),
         {"who": "su", "do": "look", "nod": -35, "at": 0}],
     shots=[M("su", 0, "wide", "ground", 0)])
# 19 ...toward the moon
beat("về phía mặt trăng.", TT,
     place={"su": [0.0, 0.0, 0]}, props=[lying(0.4, 0.4)],
     do=[F("su", "teary", 0), {"who": "su", "do": "look", "nod": -35, "at": 0},
         {"who": "su", "do": "pose", "pose": {"rarm.swing": 150, "rarm.raise": -15}, "at": 0, "keep": True}],
     shots=[M("su", 0, "wide", "ground", 0)])
# 20 everyone stands still
beat("Mọi người đứng im.", TT,
     place={"me_hoa": [-4.0, -1.0, 20], "bi": [0.0, -2.0, 0], "thao": [4.0, -1.0, -20], "khoa": [8.0, -3.0, -30]},
     do=[F("me_hoa", "shock", 0), F("bi", "terror", 0), F("thao", "shock", 0), F("khoa", "shock", 0),
         H("bi", "den_long"), H("thao", "den_long"), H("khoa", "den_ong_sao")],
     shots=[M(["me_hoa", "thao"], 0, "wide", "chest", 0)])
# 21 nobody dares to come close
beat("Không ai dám lại gần.", TT,
     place={"su": [0.0, 1.0, 0], "me_hoa": [-6.0, -2.0, 30], "thao": [6.0, -2.0, -30]},
     do=[F("su", "cry", 0), F("me_hoa", "worried", 0), F("thao", "worried", 0),
         {"who": "me_hoa", "do": "backwards", "dist": 1.5, "dur": 0.8, "at": "w2"},
         {"who": "thao", "do": "backwards", "dist": 1.5, "dur": 0.8, "at": "w2"}, H("thao", "den_long")],
     shots=[M(["su", "me_hoa", "thao"], 0, "wide", "chest", 0), M("su", "w3", "close", "chest", 10)])
# 22 I remember grandma's words
beat("Tôi nhớ lời bà.", TT,
     place={"su": [0.0, 0.0, 0]},
     do=[F("su", "teary", 0), F("su", "shock", "w2"), {"who": "su", "do": "look", "turn": 25, "at": "w2"}],
     shots=[M("su", 0, "close", "chest", 10)])
# 23 I run home as fast as I can
beat("Tôi chạy thật nhanh về nhà.", HOME,
     place={"su": [12.0, 1.0, 97]},
     do=[{"who": "su", "do": "run", "to": [-4.0, -1.0], "at": 0, "face": "worried"}], look="night",
     shots=[M("su", 0, "medium", "chest", 30, follow=True), M("su", "w3", "wide", "chest", -20, follow=True)])
# 24 I take my old lantern
beat("Tôi lấy chiếc đèn lồng cũ của tôi.", ROOM,
     place={"su": [7.0, 2.0, 0]},
     props=[{"prop": "den_long_cu", "name": "đèn lồng cũ", "on": "desk", "y": 2.0, "hide": "w2"}],
     do=[H("su", "den_long_cu", "w2"), F("su", "worried", 0), {"who": "su", "do": "look", "turn": -40, "at": 0},
         {"who": "su", "do": "look", "turn": 0, "at": "w2"}],
     shots=[M(["su", "prop:đèn lồng cũ"], 0, "medium", "chest", 15), M("su", "w3", "medium", "chest", 0)])
# 25 my hands shaking, I light the candle
beat("Tay tôi run run, thắp nến.", ROOM,
     place={"su": [7.0, 2.0, 0]},
     not_shown={"run": "Vietnamese 'run run' means trembling (his hands shake: shock twitches)"},
     do=[H("su", "den_long_cu"), F("su", "worried", 0), {"who": "su", "do": "shock", "at": "w1"},
         {"who": "su", "do": "shock", "at": "w3"}, F("su", "happy", "w5")],
     sfx=[["sparkle", "w4", 0.6]],
     shots=[M("su", 0, "close", "chest", 10)])
# 26 then I raise it to the sky
beat("Rồi tôi giơ đèn lên trời.", TT,
     place={"su": [0.0, 0.0, 0]},
     do=[H("su", "den_long_cu"), F("su", "angry", 0),
         {"who": "su", "do": "pose", "pose": {"rarm.swing": 125, "rarm.raise": -8}, "at": "w2", "keep": True}],
     shots=[M("su", 0, "medium", "chest", 10), M("su", "w2", "wide", "ground", 0)])
# 27 the light flies up like a golden thread
beat("Ánh đèn bay lên, như một sợi chỉ vàng.", TT,
     place={"su": [0.0, 0.0, 0]},
     props=[{"prop": "tia_sang", "name": "ánh đèn", "pos": [-1.2, 1.6, 5.4],
             "path": [[0, -1.2, 1.6, 0, 5.4, 0, 0.02], ["w0", -1.2, 1.6, 0, 5.4, 0, 0.02],
                      ["w3", -1.2, 1.6, 0, 5.4, 0, 1.0]]}],
     do=[H("su", "den_long_cu"), F("su", "shock", 0), F("su", "joy", "w4"),
         {"who": "su", "do": "pose", "pose": {"rarm.swing": 125, "rarm.raise": -8}, "at": 0, "keep": True}],
     sfx=[["sparkle", "w0", 0.7], ["whoosh", "w1", 0.5]],
     shots=[M("su", 0, "wide", "ground", 0), M(["su", "prop:ánh đèn"], "w4", "medium", "ground", 20)])
# 28 on the moon, under the banyan tree...
beat("Trên mặt trăng, dưới gốc cây đa,", CT,
     frames=[TREE],
     props=[{"prop": "tia_sang", "name": "ánh đèn", "pos": [6.5, 2.0, 0]}],
     shots=[M("prop:cây đa", 0, "wide", "chest", 0, move="push")])
# 29 ...someone is sitting
beat("có một người đang ngồi.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]},
     props=[{"prop": "tia_sang", "name": "ánh đèn", "pos": [6.5, 2.0, 0]}],
     contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "sad"}, F("na", "teary", 0)],
     shots=[M(["cuoi", "na"], 0, "wide", "chest", 0)])
# 30 the man in the moon
beat("Chú Cuội.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "neutral"},
         {"who": "cuoi", "do": "look", "turn": -15, "nod": 10, "at": 0.2}],
     shots=[M("cuoi", 0, "close", "chest", -10)])
# 31 he's holding Na's hand
beat("Chú đang nắm tay Na.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "sad"},
         {"who": "cuoi", "do": "pose", "pose": {"larm.swing": 40, "larm.raise": 25}, "at": 0, "keep": True},
         {"who": "na", "do": "pose", "pose": {"rarm.swing": 30, "rarm.raise": 20}, "at": 0, "keep": True},
         F("na", "cry", "w2")],
     shots=[M(["cuoi", "na"], 0, "medium", "chest", 0)])
# 32 I shout
beat("Tôi hét lên.", TT,
     place={"su": [0.0, 0.0, 0]},
     do=[H("su", "den_long_cu"), F("su", "furious", 0), {"who": "su", "do": "shock", "at": 0.1}],
     shots=[M("su", 0, "close", "chest", 10)])
# 33 "Give my sister back!"
beat("Chú ơi, trả em cho cháu!", TT,
     place={"su": [0.0, 0.0, 0]},
     do=[H("su", "den_long_cu"), F("su", "scream", 0), {"who": "su", "do": "look", "nod": -25, "at": 0},
         {"who": "su", "do": "pose", "pose": {"larm.swing": 150, "larm.raise": -15}, "at": "w3", "keep": True}],
     shots=[M("su", 0, "medium", "ground", 0), M("su", "w3", "medium", "chest", -15)])
# 34 Cuội bows his head
beat("Chú Cuội cúi đầu.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "sad"},
         {"who": "cuoi", "do": "look", "nod": 25, "at": "w2"}, F("na", "teary", 0)],
     shots=[M("cuoi", 0, "medium", "chest", -10)])
# 35 he speaks very softly
beat("Chú nói rất nhỏ.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "sad"},
         {"who": "cuoi", "do": "look", "nod": 15, "turn": -20, "at": 0}],
     shots=[M("cuoi", 0, "close", "chest", -15)])
# 36 "It's so lonely here." (Cuội's voice)
beat("Ở đây buồn lắm.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "teary"},
         {"who": "cuoi", "do": "look", "turn": 30, "at": "w1"}],
     shots=[M(["cuoi", "na"], 0, "wide", "high", 20), M("cuoi", "w2", "medium", "chest", -10)])
# 37 "I only want a friend."
beat("Chú chỉ muốn có bạn.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "cry"}, F("na", "sad", "w2"),
         {"who": "na", "do": "look", "turn": -30, "at": "w2"}],
     shots=[M("cuoi", 0, "close", "chest", -10), M(["cuoi", "na"], "w3", "medium", "chest", 10)])
# 38 I stand still
beat("Tôi đứng lặng.", TT,
     place={"su": [0.0, 0.0, 0]},
     do=[H("su", "den_long_cu"), F("su", "sad", 0)],
     shots=[M("su", 0, "close", "chest", 0, move="push")])
# 39 then I light one more lantern...
beat("Rồi tôi thắp thêm một chiếc đèn nữa,", TT,
     place={"su": [-1.0, 0.0, 20]},
     props=[{"prop": "den_troi", "name": "đèn", "pos": [1.2, 1.4, 0]}],
     do=[H("su", "den_long_cu"), F("su", "sad", 0), F("su", "happy", "w4")],
     sfx=[["sparkle", "w2", 0.6]],
     shots=[M(["su", "prop:đèn"], 0, "medium", "chest", 10)])
# 40 ...and send it up to him
beat("và thả lên cho chú.", TT,
     place={"su": [-1.0, 0.0, 20]},
     props=[sky_lantern(1.2, 1.4, "w1", "w4+1.2", 0.0, 22.0, name="đèn")],
     do=[F("su", "happy", 0), {"who": "su", "do": "pose", "pose": "both_arms_up", "at": "w1"}],
     sfx=[["whoosh", "w1", 0.4]],
     shots=[M(["su", "prop:đèn"], 0, "wide", "ground", 10)])
# 41 Cuội smiles
beat("Chú Cuội mỉm cười.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [0.0, -2.2, 20]}, contacts=[["cuoi", "na", 0, "end"]],
     props=[{"prop": "den_troi", "name": "đèn", "pos": [5.5, 1.5, 4.0],
             "path": [[0, 5.5, 1.5, 0, 9.0], [1.2, 5.5, 1.5, 20, 4.5]]}],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "shock"}, F("cuoi", "happy", "w2"),
         F("na", "happy", "w2")],
     shots=[M(["cuoi", "prop:đèn"], 0, "medium", "chest", -10)])
# 42 he lets go of Na's hand
beat("Chú buông tay Na.", CT,
     place={"cuoi": [3.0, -1.0, 0], "na": [-2.2, -2.0, 20]},
     props=[{"prop": "den_troi", "name": "đèn", "pos": [5.5, 1.5, 4.5]}],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "happy"},
         {"who": "cuoi", "do": "look", "turn": -25, "at": "w2"}, F("na", "joy", "w2"),
         {"who": "na", "do": "fly", "h": 4.0, "dur": 0.9, "at": "w2+0.2"}],
     shots=[M(["cuoi", "na"], 0, "medium", "chest", 0)])
# 43 Na slowly floats down, into my arms
beat("Na từ từ bay xuống, rơi vào vòng tay tôi.", TT,
     place={"na": [1.1, 0.0, -25], "su": [-1.1, 0.2, 25]}, flying={"na": 9.0}, contacts=[["su", "na", 0, "end"]],
     do=[H("su", "den_long_cu", 0, "w4"), F("su", "teary", 0), F("na", "joy", 0),
         {"who": "su", "do": "look", "nod": -30, "at": 0},
         {"who": "na", "do": "land", "dur": 1.6, "at": "w1"},
         {"who": "su", "do": "look", "nod": 0, "at": "w4"},
         {"who": "su", "do": "pose", "pose": "hold_forward", "at": "w6", "face": "cry", "keep": True},
         {"who": "na", "do": "pose", "pose": "hold_forward", "at": "w6+0.1", "face": "joy", "keep": True}],
     shots=[M(["su", "na"], 0, "wide", "ground", 0, world_az=True), M(["su", "na"], "w6", "medium", "chest", 0, world_az=True)])
# 44 from that year on, every Mid-Autumn night...
beat("Từ năm đó, đêm Trung Thu nào,", TT,
     place={"me_hoa": [-6.0, -1.5, 30], "bi": [-2.0, 0.0, 10], "thao": [2.0, 0.0, -10], "khoa": [6.0, -1.5, -30]},
     do=[H("bi", "den_long"), H("thao", "den_long"), H("khoa", "den_ong_sao"), F("bi", "joy", 0),
         F("thao", "happy", 0), F("khoa", "grin", 0), F("me_hoa", "happy", 0)],
     shots=[M(["bi", "thao"], 0, "wide", "chest", 0), M(["bi", "thao"], "w3", "medium", "chest", 15)])
# 45 ...the whole town sends one lantern up into the sky
beat("cả thị trấn cũng thả một chiếc đèn lên trời.", TT,
     place={"me_hoa": [-7.5, -1.5, 30], "bi": [-2.6, 0.0, 10], "thao": [2.6, 0.0, -10], "khoa": [7.5, -1.5, -30]},
     props=[sky_lantern(-6.0, -5.0, 0.0, 3.4, 5.0, 26.0, name="đèn6"), sky_lantern(-2.0, -7.0, 0.0, 3.4, 6.5, 24.0, name="đèn2"),
            sky_lantern(3.0, -6.0, 0.0, 3.4, 5.5, 25.0, name="đèn3"), sky_lantern(7.0, -5.0, 0.0, 3.4, 7.0, 23.0,
                                                                                name="đèn4"),
            sky_lantern(0.0, -10.0, 0.0, 3.4, 6.0, 28.0)],
     do=[{"who": w, "do": "pose", "pose": "both_arms_up", "at": "w3", "face": "joy"} for w in ("bi", "thao", "khoa",
                                                                                             "me_hoa")],
     shots=[M(["prop:đèn trời", "bi", "thao"], 0, "medium", "chest", 0, world_az=True),
            M(["bi", "thao"], "w5", "wide", "ground", 0, world_az=True)])
# 46 for Cuội
beat("Cho chú Cuội.", CT,
     place={"cuoi": [3.0, -1.0, 0]},
     props=[{"prop": "den_troi", "name": "đèn", "pos": [5.5, 1.5, 4.5]},
            {"prop": "den_troi", "name": "đèn2", "pos": [-1.0, 0.0, 6.0]},
            {"prop": "den_troi", "name": "đèn3", "pos": [1.0, -6.0, 7.5]}],
     do=[{"who": "cuoi", "do": "sit", "on": "rock", "at": 0, "face": "joy"}, {"who": "cuoi", "do": "wave", "at": 0.2}],
     shots=[M("cuoi", 0, "medium", "chest", -10)])
# 47 and Na ties her lantern to her hand
beat("Còn Na, thì buộc đèn lồng vào tay.", TT,
     place={"na": [1.4, 0.0, -10], "su": [-2.6, 0.5, 20]},
     do=[H("na", "den_ong_sao"), F("na", "smug", 0), F("su", "happy", 0),
         {"who": "na", "do": "pose", "pose": {"rarm.swing": 100, "rarm.raise": -5}, "at": "w4", "keep": True}],
     shots=[M(["na", "su"], 0, "medium", "chest", 0), M("na", "w4", "medium", "chest", -15)])
# 48 with three strings
beat("Bằng ba sợi dây.", TT,
     place={"na": [1.4, 0.0, -10], "su": [-2.6, 0.5, 20]},
     do=[H("na", "den_ong_sao"), F("na", "grin", 0), F("su", "joy", "w2"),
         {"who": "na", "do": "hop", "at": "w2"}],
     shots=[M("na", 0, "close", "chest", -10)])

plan = {"cast": {"su": "su", "na": "na", "ba": "ba_noi", "cuoi": "cuoi", "tun": "tun", "bi": "bi", "mit": "mit",
                 "thao": "thao", "khoa": "khoa", "me_hoa": "me_hoa"},
        "fps": 48,
        "belly": False,
        "beats": B}
script = open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split()
words = [w for b in B for w in b["text"].split()]
if words != script:
    for k, (a, b) in enumerate(zip(words, script)):
        if a != b:
            sys.exit("word mismatch at %d: %r vs %r" % (k, a, b))
    sys.exit("length mismatch %d vs %d" % (len(words), len(script)))
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("beats", len(B))
