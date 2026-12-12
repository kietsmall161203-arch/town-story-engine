"""Staging for the demo "Cuộc Gọi Lúc 2 Giờ" -> bounce/clips/cuoc_goi/plan.json   (python scripts/cuoc_goi/make_plan.py)

A short horror-comedy: at 2 a.m. a strange number calls Sú ("Sú ơi... mở cửa sổ ra..."), something scratches at the
window of his 9th-floor room, he runs into the red hallway and bangs on Anh Tuấn's door... and Tuấn was the caller:
his cat climbed onto Sú's window ledge. The cat moves in and takes Sú's bed.
Sets: phong_toi (night bedroom with a real window over the city), hanh_lang (red apartment corridor, door 902 open).
Props: phone, meo / meo_toi / meo_nam (render/proplib.py), door_leaf. 48 fps.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "cuoc_goi")
ROOM, HALL = "phong_toi", "hanh_lang"
WINDOW = {"name": "cửa sổ", "pos": [6.0, -10.0, 3.2], "size": [6.0, 1.0, 4.8]}
LEDGE = [7.3, -10.8, 3.0]
PHONE_EAR = {"rarm.swing": 140, "rarm.twist": 40, "head.tilt": 12}
KNOCK = {"rarm.swing": 95, "rarm.twist": -10, "torso.twist": -8}
DOOR = [-1.8, -5.9, 0.0]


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


def P(who, pose, at=0, keep=True, **kw):
    d = {"who": who, "do": "pose", "pose": pose, "at": at, "keep": keep}
    d.update(kw)
    return d


def cat(prop="meo", name="con mèo", pos=LEDGE, yaw=0, **kw):
    d = {"prop": prop, "name": name, "pos": list(pos), "yaw": yaw}
    d.update(kw)
    return d


def door(open_at=None, opened=False):
    if opened:
        return {"prop": "door_leaf", "name": "cửa", "pos": DOOR, "path": [[0, DOOR[0], DOOR[1], -100, 0]]}
    d = {"prop": "door_leaf", "name": "cửa", "pos": DOOR}
    if open_at is not None:
        d["path"] = [[0, DOOR[0], DOOR[1], 0, 0], [open_at, DOOR[0], DOOR[1], 0, 0],
                     [open_at + "+0.45", DOOR[0], DOOR[1], -100, 0]]
    return d


B = []


def beat(text, set_, **kw):
    b = {"text": text, "set": set_, "life": [0, 0]}
    b.update(kw)
    B.append(b)


# 0 HOOK: the phone blares, Sú jolts on the edge of his bed, the clock says 02:00
beat("Hai giờ sáng,", ROOM,
     place={"su": [-5.9, -3.0, -90]},
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "shock"}, H("su", "phone"),
         {"who": "su", "do": "shock", "at": 0.05}, P("su", "hold_forward", 0.1)],
     sfx=[["phone_ring", 0, 0.9]],
     shots=[M("su", 0, "medium", "chest", -20, move="push")])
# 1 my phone rings
beat("điện thoại tôi reo.", ROOM,
     place={"su": [-5.9, -3.0, -90]},
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "worried"}, H("su", "phone"),
         P("su", "hold_forward", 0), {"who": "su", "do": "look", "nod": 18, "at": 0.1}],
     sfx=[["phone_ring", 0.2, 0.8]],
     shots=[M("su", 0, "close", "chest", -30)])
# 2 unknown number
beat("Số lạ.", ROOM,
     place={"su": [-5.9, -3.0, -90]},
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "sus"}, H("su", "phone"), P("su", "hold_forward", 0)],
     shots=[M("su", 0, "xclose", "chest", 0)])
# 3 the whisper (Tuấn, not recognised): "Sú... open the window..."
beat("Sú ơi... mở cửa sổ ra...", ROOM,
     place={"su": [-5.9, -3.0, -90]},
     frames=[WINDOW],
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "worried"}, H("su", "phone"),
         P("su", PHONE_EAR, 0), F("su", "terror", "w1")],
     sfx=[["ui_glitch", "w2", 0.35]],
     shots=[M("su", 0, "close", "chest", -15), M("prop:cửa sổ", "w2", "medium", "chest", 0, world_az=True, move="push")])
# 4 I live on the 9th floor (the city far below the window)
beat("Nhà tôi ở tầng chín.", ROOM,
     place={"su": [0.6, -8.0, 15]},
     frames=[WINDOW],
     do=[H("su", "phone"), F("su", "shock", 0), P("su", "hold_forward", 0)],
     shots=[M(["su", "prop:cửa sổ"], 0, "medium", "chest", 0, world_az=True)])
# 5 then scratching... right outside the glass (black shape, glowing eyes)
beat("Rồi có tiếng cào... ngay ngoài cửa kính.", ROOM,
     place={"su": [0.6, -8.0, 15]},
     props=[cat("meo_toi", "con mèo")],
     do=[H("su", "phone"), F("su", "terror", "w4"), {"who": "su", "do": "backwards", "to": [-1.6, -4.5], "at": "w5"}],
     sfx=[["ui_scratch", "w2", 0.7], ["ui_scratch", "w3", 0.6], ["ui_scratch", "w6", 0.7]],
     shots=[M("prop:con mèo", 0, "close", "chest", 0, world_az=True, move="push"),
            M("su", "w5", "medium", "chest", 0, world_az=True)])
# 6 I run into the hallway and bang on the next door
beat("Tôi lao ra hành lang, đập cửa phòng bên cạnh.", HALL,
     place={"su": [-14.0, -3.0, -90]},
     props=[door()],
     do=[{"who": "su", "do": "run", "to": [-2.9, -4.4], "at": 0, "face": "terror"},
         {"who": "su", "do": "turn", "yaw": 150, "at": "w5"}, P("su", KNOCK, "w6", keep=False, hold=0.25),
         P("su", KNOCK, "w8", keep=False, hold=0.25)],
     sfx=[["wood_knock", "w6", 0.9], ["wood_knock", "w7", 0.9], ["wood_knock", "w8", 0.9]],
     shots=[M("su", 0, "wide", "chest", 30, follow=True), M(["su", "prop:cửa"], "w5", "medium", "chest", 90,
                                                              world_az=True)])
# 7 "Anh Tuấn! A ghost!"
beat("Anh Tuấn ơi! Có ma!", HALL,
     place={"su": [-2.9, -4.4, 150]},
     props=[door()],
     do=[F("su", "scream", 0), P("su", KNOCK, 0, keep=False, hold=0.2), P("su", KNOCK, "w2", keep=False, hold=0.2),
         P("su", KNOCK, "w4", keep=False, hold=0.2)],
     sfx=[["wood_knock", 0.05, 1.0], ["wood_knock", "w2", 1.0], ["wood_knock", "w4", 1.0]],
     shots=[M("su", 0, "close", "chest", 0)])
# 8 the door opens
beat("Cửa mở.", HALL,
     place={"su": [-2.9, -4.4, 150]},
     props=[door("w0")],
     do=[F("su", "shock", "w1")],
     sfx=[["door_open", "w0", 0.9]],
     shots=[M(["su", "prop:cửa"], 0, "medium", "chest", 90, world_az=True)])
# 9 Tuấn, phone in hand, white as a sheet
beat("Anh Tuấn cầm điện thoại, mặt tái mét.", HALL,
     place={"su": [-3.6, -3.6, 150], "tuan": [0.4, -6.6, 50]},
     props=[door(opened=True)],
     do=[H("tuan", "phone"), P("tuan", "hold_forward", 0), F("tuan", "terror", 0), F("su", "terror", 0),
         {"who": "tuan", "do": "shock", "at": "w6"}],
     shots=[M("tuan", 0, "medium", "chest", 0, world_az=True), M("tuan", "w5", "close", "chest", 0, world_az=True)])
# 10 "Ghost? What ghost! I was calling you!"
beat("Ma đâu mà ma! Anh gọi em đấy!", HALL,
     place={"su": [-3.0, -4.0, 150], "tuan": [0.4, -6.6, 50]},
     props=[door(opened=True)],
     do=[H("tuan", "phone"), F("tuan", "angry", 0), P("tuan", {"rarm.swing": 100, "rarm.twist": -30}, 0),
         F("su", "shock", "w4"), {"who": "tuan", "do": "look", "nod": 10, "at": "w4"}],
     shots=[M("tuan", 0, "medium", "chest", 0, world_az=True), M("tuan", "w4", "close", "chest", 0,
                                                                          world_az=True)])
# 11 "My cat..."
beat("Con mèo nhà anh", HALL,
     place={"su": [-3.0, -4.0, 150], "tuan": [0.4, -6.6, 50]},
     props=[door(opened=True)],
     do=[H("tuan", "phone"), F("tuan", "furious", 0), {"who": "tuan", "do": "point", "xy": [-30, -8], "at": 0.1}],
     shots=[M("tuan", 0, "medium", "chest", 0, world_az=True)])
# 12 "...climbed onto your window!" (the orange cat on the ledge, lit)
beat("trèo sang cửa sổ nhà em rồi!", ROOM,
     frames=[WINDOW],
     props=[cat("meo", "con mèo")],
     sfx=[["ui_pop", "w2", 0.5]],
     shots=[M("prop:cửa sổ", 0, "medium", "chest", 0, world_az=True), M("prop:con mèo", "w3", "close", "chest", 0,
                                                                         world_az=True, move="push")])
# 13 I open the window
beat("Tôi mở cửa sổ.", ROOM,
     place={"su": [1.8, -8.2, -15]},
     frames=[WINDOW],
     props=[cat("meo", "con mèo")],
     do=[F("su", "sus", 0), P("su", "hold_forward", 0.1)],
     sfx=[["whoosh", "w1", 0.4]],
     shots=[M(["su", "prop:cửa sổ"], 0, "medium", "chest", 0, world_az=True)])
# 14 the cat jumps in
beat("Con mèo nhảy vào,", ROOM,
     place={"su": [1.0, -6.5, -15]},
     props=[cat("meo", "con mèo", path=[[0, LEDGE[0], LEDGE[1], 0, LEDGE[2]], ["w1", LEDGE[0], LEDGE[1], 0, LEDGE[2]],
                                       ["w2", 6.6, -9.0, 20, 5.0], ["w3", 5.6, -6.8, 30, 0.0]])],
     do=[F("su", "shock", "w2"), {"who": "su", "do": "look", "turn": -30, "at": "w2"}],
     sfx=[["whoosh", "w2", 0.5], ["ui_drop", "w3", 0.5]],
     shots=[M(["su", "prop:con mèo"], 0, "wide", "chest", 0, world_az=True)])
# 15 lies down on my bed...
beat("nằm lên giường tôi...", ROOM,
     place={"su": [-2.4, 1.6, 15]},
     props=[cat("meo_nam", "con mèo", pos=[-8.4, -2.0, 2.55], yaw=-50)],
     do=[F("su", "angry", "w2")],
     sfx=[["ui_pop", 0.1, 0.4]],
     shots=[M("prop:con mèo", 0, "close", "chest", 0, world_az=True), M(["su", "prop:con mèo"], "w2", "medium", "chest",
                                                                        0, world_az=True)])
# 16 as if IT owned the place
beat("như thể nó mới là chủ nhà.", ROOM,
     place={"su": [-2.4, 1.6, 15]},
     props=[cat("meo_nam", "con mèo", pos=[-8.4, -2.0, 2.55], yaw=-50)],
     do=[F("su", "sus", 0), P("su", "arms_crossed", 0.1)],
     shots=[M("su", 0, "medium", "chest", 0, world_az=True), M("prop:con mèo", "w4", "close", "chest", 0,
                                                              world_az=True, move="push")])

plan = {"cast": {"su": "su", "tuan": "tuan"}, "fps": 48, "belly": False, "beats": B}
script = open(os.path.join(CLIP, "script.txt"), encoding="utf8").read().split()
words = [w for b in B for w in b["text"].split()]
if words != script:
    for k, (a, b) in enumerate(zip(words, script)):
        if a != b:
            sys.exit("word mismatch at %d: %r vs %r" % (k, a, b))
    sys.exit("length mismatch %d vs %d" % (len(words), len(script)))
json.dump(plan, open(os.path.join(CLIP, "plan.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("beats", len(B))
