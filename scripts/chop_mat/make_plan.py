"""plan.json for "Chớp Mắt Là MẤT" (bounce/clips/chop_mat). Run: python scripts/chop_mat/make_plan.py"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "chop_mat")
SF, HALL = "school_front", "school_hall"
TACH = [10.0, 3.5, 120]                         # the photographer, off to the side, facing the class
ROW = [-7.2, -3.6, 0.0, 3.6, 7.2]              # class photo row (y = -1)

B = []


def beat(text, set_, **kw):
    b = {"text": text, "set": set_}
    b.update(kw)
    if "followers" in kw or len(kw.get("place", {})) >= 3:
        b.setdefault("life", [0, 0])                 # crowded already: no walkers crossing the lineup
    b.setdefault("life", [2, 0] if set_ in (SF, HALL) else [0, 0])
    B.append(b)


def row(names, y=-1.0, xs=ROW):
    return {n: [x, y, 0] for n, x in zip(names, xs) if n}


def blink(who, t0, n=3, gap=0.28, word=None):
    """Quick blinks: eyes shut for 0.12 s, then his own face again."""
    out = []
    for k in range(n):
        t = "%s+%.2f" % (word, t0 + k * gap) if word else t0 + k * gap
        t2 = "%s+%.2f" % (word, t0 + k * gap + 0.12) if word else t0 + k * gap + 0.12
        out += [{"who": who, "do": "face", "face": "sleep", "at": t}, {"who": who, "do": "face", "face": None, "at": t2}]
    return out


def M(on, at=0, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


CLASS = ["kai", "ben", "mia", "lily", "milo"]

# 0 hook: flash, a kid with shut eyes vanishes in the first second; again on "biến mất"
beat("Ở thị trấn này, ai chớp mắt trong ảnh lớp sẽ biến mất mãi mãi.", SF,
     place=dict(row(CLASS), tach=TACH),
     do=[{"who": "mia", "do": "face", "face": "sleep", "at": 0},
         {"who": "tach", "do": "photo", "at": 0.5, "face": "smug"},
         {"who": "mia", "do": "vanish", "at": 0.55},
         {"who": "kai", "do": "fall_back", "at": 0.65, "face": "terror"},
         {"who": "lily", "do": "backwards", "dist": 2.5, "dur": 0.8, "at": 0.3},
         {"who": "lily", "do": "face", "face": "terror", "at": 0.3},
         {"who": "ben", "do": "face", "face": "sleep", "at": "w5"},
         {"who": "tach", "do": "photo", "at": "w10", "face": "smug"},
         {"who": "ben", "do": "vanish", "at": "w11"},
         {"who": "milo", "do": "pose", "pose": "hands_on_head", "face": "scream", "at": "w12"}],
     shots=[M("mia", 0, kick=0.2), M("lily", "w2", "close"), M("tach", "w6", az=-35), M("ben", "w9", "medium", punch="w11"),
            M("milo", "w12", "close")])
# 1 last year Tèo sneezed right at the flash
beat("Năm ngoái, Tèo hắt xì đúng lúc đèn nháy.", SF,
     place=dict(row(["kai", "teo", "lily"], xs=[-3.9, 0, 3.9]), tach=TACH),
     do=[{"who": "teo", "do": "face", "face": "pain", "at": "w2"},
         {"who": "teo", "do": "shock", "face": "scream", "at": "w4"},
         {"who": "teo", "do": "face", "face": "sleep", "at": "w5"},
         {"who": "tach", "do": "photo", "at": "w7", "face": "smug"}],
     shots=[M("teo", 0), M("teo", "w4", "close"), M("tach", "w6", az=-35)])
# 2 click!
beat("Tách!", SF,
     place=dict(row(["kai", "teo", "lily"], xs=[-3.9, 0, 3.9]), tach=TACH),
     do=[{"who": "teo", "do": "face", "face": "sleep", "at": 0},
         {"who": "teo", "do": "vanish", "at": 0.3}],
     shots=[M("teo", 0, "close", punch=0.3)])
# 3 gone
beat("Mất.", SF,
     place=row(["kai", None, "lily"], xs=[-3.9, 0, 3.9]),
     do=[{"who": "kai", "do": "face", "face": "terror", "at": 0},
         {"who": "lily", "do": "pose", "pose": "hands_on_face", "face": "shock", "at": 0}],
     shots=[M(["kai", "lily"], 0, "wide")])
# 4 the class next door lost seventeen
beat("Lớp bên cạnh mất mười bảy đứa.", SF,
     place=row(["ivy", None, "dex", None, "zoe"], y=-1.0, xs=[-6, -3, 0, 3, 6]),
     do=[{"who": "dex", "do": "face", "face": "sad", "at": 0},
         {"who": "ivy", "do": "face", "face": "cry", "at": "w3"},
         {"who": "zoe", "do": "face", "face": "sad", "at": 0}],
     signs=[{"text": "-17", "over": "dex", "show": "w3"}],
     shots=[M(["ivy", "zoe"], 0, "wide"), M("dex", "w4")])
# 5 the whole school practises wide eyes for a week
beat("Nên trước ngày chụp, cả trường tập trợn mắt suốt một tuần.", HALL,
     place={"kai": [-1.6, 1.5, 0], "lily": [1.6, 1.5, 0]},
     followers=[{"leader": "kai", "n": 14, "cols": 5, "gap": 4.0, "back": 4.0, "row": 3.4,
                 "face": "shock", "face_at": "w5", "face_step": 0.03}],
     do=[{"who": "kai", "do": "face", "face": "shock", "at": "w5"},
         {"who": "lily", "do": "face", "face": "shock", "at": "w6"},
         {"who": "lily", "do": "pose", "pose": "hands_on_head", "at": "w8"}],
     life=[0, 0],
     shots=[M("kai", 0), M("kai", "w4", "wide", "high"), M("lily", "w8", "close")])
# 6 and me?
beat("Còn tôi?", SF, place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "pose", "pose": "shrug", "at": 0.05}],
     shots=[M("su", 0, az=10)])
# 7 I'm Sú, the biggest blinker in town
beat("Tôi là Sú, đứa chớp mắt nhiều nhất thị trấn.", SF, place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "wave", "at": "w1"}] + blink("su", 0.0, 4, 0.26, "w4"),
     shots=[M("su", 0, az=-10), M("su", "w4", "close", az=10)])
# 8 forty times a minute
beat("Bốn mươi lần một phút.", SF, place={"su": [0, 1.5, 0]},
     do=blink("su", 0.05, 5, 0.25),
     signs=[{"text": "40", "over": "su", "show": "w0"}],
     shots=[M("su", 0)])
# 9 every year Bông holds my eyes open with two fingers
beat("Năm nào Bông, bạn thân tôi, cũng đứng cạnh, banh mắt tôi ra bằng hai ngón tay.", SF,
     place={"su": [1.8, 1.0, -15], "bong": [-5.0, -3.0, 0]},
     do=[{"who": "bong", "do": "wave", "at": "w2", "face": "happy"},
         {"who": "bong", "do": "walk", "to": [-1.8, 1.0], "at": "w6"},
         {"who": "bong", "do": "turn", "yaw": -75, "at": "w9"},
         {"who": "bong", "do": "pose", "pose": "hold_forward", "face": "smug", "at": "w10", "keep": True},
         {"who": "su", "do": "turn", "yaw": 40, "at": "w9"},
         {"who": "su", "do": "face", "face": "shock", "at": "w11"}],
     shots=[M("bong", 0, az=10), M("bong", "w6", "medium", follow=True), M(["su", "bong"], "w10", "medium", world_az=True),
            M("su", "w13", "close", az=-25)])
# 10 one more rule
beat("À, còn một luật nữa.", SF, place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "pose", "pose": "think", "at": "w1"}],
     shots=[M("su", 0, az=15)])
# 11 if the whole school shuts its eyes in one photo, the vanished come back
beat("Nếu cả trường cùng nhắm mắt trong một tấm ảnh, ai đã biến mất sẽ quay về.", SF,
     place=dict(row(["kai", "mia", "lily", "teo", "milo"]), tach=TACH),
     do=[{"who": "mia", "do": "hide", "at": 0}, {"who": "teo", "do": "hide", "at": 0}]
     + [{"who": n, "do": "face", "face": "sleep", "at": "w%d+%.2f" % (4, 0.1 * k)} for k, n in enumerate(["kai", "lily", "milo"])]
     + [{"who": "tach", "do": "photo", "at": "w9", "face": "shock"},
        {"who": "mia", "do": "show", "keep": True, "poof": True, "at": "w14"},
        {"who": "teo", "do": "show", "keep": True, "poof": True, "at": "w15"},
        {"who": "mia", "do": "face", "face": "joy", "at": "w14"},
        {"who": "teo", "do": "face", "face": "joy", "at": "w15"}],
     shots=[M(["kai", "milo"], 0, "wide"), M("lily", "w4", "close"), M("tach", "w8", az=-35),
            M(["mia", "teo"], "w12", "medium", world_az=True)])
# 12 nobody has dared to try
beat("Nhưng chưa ai dám thử.", HALL,
     place={"kai": [-2.6, 1.0, 15], "lily": [2.6, 1.0, -15]},
     do=[{"who": "kai", "do": "pose", "pose": "shrug", "face": "worried", "at": "w1"},
         {"who": "lily", "do": "pose", "pose": "cover", "face": "terror", "at": "w3"}],
     shots=[M("kai", 0), M("lily", "w3", "close")])
# 13 this year the photographer is Mr Tách
beat("Năm nay, thợ ảnh là chú Tách.", SF, place={"tach": [0, 1.5, 0]},
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w6+1"},
         {"who": "tach", "do": "face", "face": "evil", "at": "w5"}],
     shots=[M("tach", 0, height="ground", az=15), M("tach", "w5", "close", punch="w5")])
# 14 he only counts to two
beat("Chú Tách chỉ đếm đến hai.", SF, place={"tach": [0, 1.5, 0]},
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w5+1"},
         {"who": "tach", "do": "face", "face": "smug", "at": 0}],
     signs=[{"text": "1, 2", "over": "tach", "show": "w4"}],
     shots=[M("tach", 0, az=-15)])
PHOTO = dict(row(["kai", "bong", "su", "lily"], xs=[-6.8, -2.2, 2.2, 6.8]), tach=TACH)
# 15 one
beat("Một.", SF, place=PHOTO,
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w0+1"},
         {"who": "su", "do": "face", "face": "shock", "at": 0}],
     signs=[{"text": "1", "over": "tach", "show": "w0"}],
     shots=[M("tach", 0, "close", az=-35)])
# 16 two
beat("Hai.", SF, place=PHOTO,
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w0+1"},
         {"who": "su", "do": "face", "face": "shock", "at": 0},
         {"who": "bong", "do": "face", "face": "sleep", "at": 0.25}],
     signs=[{"text": "2", "over": "tach", "show": "w0"}],
     shots=[M(["bong", "su"], 0, "medium")])
# 17 click!
beat("Tách!", SF, place=PHOTO,
     do=[{"who": "tach", "do": "photo", "at": 0.05, "face": "evil"},
         {"who": "su", "do": "face", "face": "shock", "at": 0},
         {"who": "bong", "do": "face", "face": "sleep", "at": 0}],
     shots=[M(["kai", "lily"], 0, "wide")])
# 18 I didn't blink
beat("Tôi không chớp.", SF, place=PHOTO,
     do=[{"who": "su", "do": "face", "face": "shock", "at": 0},
         {"who": "su", "do": "pose", "pose": "hips", "face": "grin", "at": "w2"},
         {"who": "bong", "do": "face", "face": "sleep", "at": 0}],
     shots=[M("su", 0, "close")])
# 19 but Bông did (and is gone)
beat("Nhưng Bông thì có.", SF, place=PHOTO,
     do=[{"who": "bong", "do": "face", "face": "sleep", "at": 0},
         {"who": "bong", "do": "vanish", "at": "w3"}],
     shots=[M("bong", 0, "close", punch="w3")])
# 20 where Bông stood: nothing
beat("Chỗ Bông đứng trống trơn.", SF,
     place=dict(row(["kai", None, "su", "lily"], xs=[-6.8, -2.2, 2.2, 6.8])),
     do=[{"who": "su", "do": "turn", "yaw": 40, "at": 0},
         {"who": "su", "do": "face", "face": "terror", "at": "w1"},
         {"who": "su", "do": "pose", "pose": "hands_on_head", "face": "scream", "at": "w3"}],
     shots=[M("su", 0, "medium", az=-10, world_az=True), M("su", "w3", "close")])
# 21 I go all over school begging everyone to shut their eyes
beat("Tôi đi khắp trường xin mọi người nhắm mắt.", HALL,
     place={"su": [-9, 1.5, -90], "kai": [1.5, -2.5, 30], "lily": [5.5, -2.5, -20]},
     do=[{"who": "su", "do": "walk", "to": [-1.0, 1.5], "at": 0},
         {"who": "su", "do": "turn", "yaw": -60, "at": "w4"},
         {"who": "su", "do": "pose", "pose": "hold_forward", "face": "teary", "at": "w5"}],
     shots=[M("su", 0, follow=True), M("su", "w5", "medium", az=-20)])
# 22 everyone shakes their head
beat("Ai cũng lắc đầu.", HALL,
     place={"su": [-1.0, 1.5, -60], "kai": [1.5, -2.5, 30], "lily": [5.5, -2.5, -20]},
     do=[{"who": "kai", "do": "pose", "pose": "arms_crossed", "face": "angry", "at": 0},
         {"who": "kai", "do": "look", "turn": 30, "at": "w1"},
         {"who": "kai", "do": "look", "turn": -30, "at": "w2"},
         {"who": "kai", "do": "look", "turn": 25, "at": "w3"},
         {"who": "lily", "do": "look", "turn": -30, "at": "w2"},
         {"who": "lily", "do": "look", "turn": 30, "at": "w3"}],
     shots=[M("kai", 0), M("lily", "w2", "close")])
# 23 what if I vanish?
beat("Lỡ mình biến mất thì sao?", HALL,
     place={"lily": [5.5, -2.5, -20]},
     do=[{"who": "lily", "do": "pose", "pose": "hands_on_head", "face": "terror", "at": "w1"}],
     shots=[M("lily", 0, "close")])
# 24 I ask the teacher
beat("Tôi xin cô giáo.", HALL,
     place={"su": [-1.6, 1.0, -50], "teacher": [1.8, 1.0, 40]},
     do=[{"who": "su", "do": "pose", "pose": "hold_forward", "face": "teary", "at": "w1"}],
     shots=[M(["su", "teacher"], 0, "medium", world_az=True)])
# 25 she says don't be silly
beat("Cô bảo đừng dại.", HALL,
     place={"su": [-1.6, 1.0, -50], "teacher": [1.8, 1.0, 40]},
     do=[{"who": "teacher", "do": "point", "xy": [-1.6, 1.0], "face": "angry", "at": "w1"}],
     shots=[M("teacher", 0, "close", az=-10)])
# 26 I go home and cry on my bed
beat("Tôi về nhà, nằm khóc.", "bedroom",
     place={"su": [-6, -1, 0]},
     do=[{"who": "su", "do": "lie", "on": "bed", "face": "cry", "at": 0}],
     shots=[M("su", 0, "medium", "high")])
# 27 then I remember
beat("Rồi tôi chợt nhớ ra.", "bedroom",
     place={"su": [-6, -1, 0]},
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "sad"},
         {"who": "su", "do": "shock", "at": "w2"}],
     shots=[M("su", 0, pose_at="w1")])
# 28 everyone has lost someone
beat("Ai cũng có một người đã biến mất.", SF,
     place=row(["kai", None, "lily", None, "milo"], xs=[-6, -3, 0, 3, 6]),
     do=[{"who": n, "do": "face", "face": "sad", "at": 0} for n in ("kai", "lily", "milo")],
     shots=[M(["kai", "milo"], 0, "wide"), M("lily", "w5")])
# 29 a friend, a little sister, a big brother
beat("Một người bạn, một đứa em, một người anh.", SF,
     place=row(["kai", None, "lily", None, "milo"], xs=[-6, -3, 0, 3, 6]),
     do=[{"who": "kai", "do": "point", "xy": [-3, -1], "face": "sad", "at": "w0"},
         {"who": "lily", "do": "face", "face": "cry", "at": "w3"},
         {"who": "milo", "do": "face", "face": "teary", "at": "w6"}],
     shots=[M("kai", 0, "close"), M("lily", "w3", "close"), M("milo", "w6", "close")])
# 30 next morning I shout in the school yard
beat("Sáng hôm sau, tôi đứng giữa sân hét: \"Ai muốn người mình thương quay về, nhắm mắt lại!\"", SF,
     place={"su": [0, 2.5, 0]},
     followers=[{"leader": "su", "n": 20, "cols": 5, "gap": 4.0, "back": 4.0, "row": 3.4}],
     do=[{"who": "su", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w6"},
         {"who": "su", "do": "point", "xy": [0, -6], "face": "angry", "at": "w14"}],
     shots=[M("su", 0), M("su", "w6", "close", punch="w7"), M("su", "w10", "wide", "high")])
# 31 one by one they shut their eyes
beat("Từng đứa một nhắm mắt.", SF,
     place={"su": [0, 2.5, 0]},
     followers=[{"leader": "su", "n": 20, "cols": 5, "gap": 4.0, "back": 4.0, "row": 3.4,
                 "face": "sleep", "face_at": "w0", "face_step": 0.05}],
     do=[{"who": "su", "do": "face", "face": "teary", "at": 0}],
     shots=[M("su", 0, "medium", az=10)])
# 32 then the whole school
beat("Rồi cả trường.", SF,
     place={"su": [0, 2.5, 0]},
     followers=[{"leader": "su", "n": 30, "cols": 6, "gap": 4.0, "back": 4.0, "row": 3.4, "face": "sleep"}],
     do=[{"who": "su", "do": "face", "face": "sleep", "at": "w1"}],
     shots=[M("su", 0, "wide", "high", az=-15)])
# 33 Mr Tách presses the shutter with shaking hands
beat("Chú Tách run run bấm máy.", SF, not_shown={"run": "'run run' is Vietnamese for trembling; he shakes"},
     place={"tach": [0, 1.5, 0]},
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w4"},
         {"who": "tach", "do": "face", "face": "worried", "at": 0},
         {"who": "tach", "do": "shock", "at": "w2"},
         {"who": "tach", "do": "photo", "at": "w4+0.1", "face": "terror"}],
     shots=[M("tach", 0, "close"), M("tach", "w3", "medium", az=20)])
# 34 click!
beat("Tách!", SF,
     place={"su": [0, 2.5, 0], "tach": [9, 6, 130]},
     followers=[{"leader": "su", "n": 30, "cols": 6, "gap": 4.0, "back": 4.0, "row": 3.4, "face": "sleep"}],
     do=[{"who": "su", "do": "face", "face": "sleep", "at": 0},
         {"who": "tach", "do": "photo", "at": 0.05, "face": "terror"}],
     shots=[M("su", 0, "wide", "high")])
# 35 Tèo comes back
beat("Tèo quay về.", SF,
     place={"teo": [0, 1.5, 0]},
     do=[{"who": "teo", "do": "show", "poof": True, "at": 0.1},
         {"who": "teo", "do": "face", "face": "joy", "at": 0.15},
         {"who": "teo", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w1"}],
     shots=[M("teo", 0)])
# 36 the seventeen from next door come back
beat("Mười bảy đứa lớp bên quay về.", SF,
     place={"dex": [0, 2.5, 0]},
     followers=[{"leader": "dex", "n": 17, "cols": 6, "gap": 4.0, "back": 4.0, "row": 3.4, "appear": "w0",
                 "appear_step": 0.05, "face": "joy"}],
     do=[{"who": "dex", "do": "show", "poof": True, "at": 0.05},
         {"who": "dex", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w4"}],
     shots=[M("dex", 0, "wide", "high")])
# 37 and Bông comes back, still holding my eyes open
beat("Và Bông quay về, tay vẫn đang banh mắt cho tôi.", SF,
     place={"su": [1.9, 1.0, 40], "bong": [-1.9, 1.0, -75]},
     do=[{"who": "su", "do": "face", "face": "sleep", "at": 0},
         {"who": "bong", "do": "show", "poof": True, "at": "w2"},
         {"who": "bong", "do": "pose", "pose": "hold_forward", "face": "joy", "at": "w2", "keep": True},
         {"who": "su", "do": "face", "face": "shock", "at": "w6"},
         {"who": "su", "do": "face", "face": "joy", "at": "w9"}],
     shots=[M("su", 0, "medium", az=-25), M(["su", "bong"], "w2", "medium", world_az=True), M("su", "w8", "close", az=-30)])
# 38 and Mr Tách?
beat("Còn chú Tách?", SF, place={"tach": [0, 1.5, 0]},
     do=[{"who": "tach", "do": "hold", "item": "camera", "at": 0, "until": "w2+1"},
         {"who": "tach", "do": "face", "face": "happy", "at": 0}],
     shots=[M("tach", 0, "close")])
# 39 he blinked
beat("Chú chớp mắt.", SF, place={"tach": [0, 1.5, 0]},
     do=[{"who": "tach", "do": "face", "face": "sleep", "at": "w1"},
         {"who": "tach", "do": "vanish", "at": "w2"}],
     shots=[M("tach", 0, "close")])

for b in B:
    for sg in b.get("signs", []):
        if "over" in sg:
            sg.setdefault("z", 7.8)

plan = {"cast": {"su": "su", "bong": "nora", "tach": "fogg", "teo": "theo", "teacher": "teacher", "kai": "kai",
                 "ben": "ben", "mia": "mia", "lily": "lily", "milo": "milo", "ivy": "ivy", "dex": "dex", "zoe": "zoe"},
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
