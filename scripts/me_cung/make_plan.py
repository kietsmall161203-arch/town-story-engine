"""Staging for "Đừng Vào Mê Cung" -> bounce/clips/me_cung/plan.json   (python scripts/me_cung/make_plan.py)"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CLIP = os.path.join(ROOT, "bounce", "clips", "me_cung")
GATE, HALL, DEAD, EXIT, AIR, ROOM, PG = "maze_gate", "maze_hall", "maze_deadend", "maze_exit", "maze_aerial", \
    "bedroom", "playground"
GK = {"name": "gk", "pos": [0, -10, 0], "size": [12.8, 8, 23.7]}            # the Gatekeeper's body (scale 3.2)
GKF = {"name": "gkface", "pos": [0, -4.2, 16.0], "size": [7.7, 6.4, 6.4]}   # its face
SHUT = [{"prop": "maze_door", "name": "gate", "pos": [-3.7, -15.5, 0]},
        {"prop": "maze_door", "name": "gate2", "pos": [3.7, -15.5, 0]}]
OPEN = [{"prop": "maze_door", "name": "gate", "pos": [-10.6, -15.5, 0]},
        {"prop": "maze_door", "name": "gate2", "pos": [10.6, -15.5, 0]}]
GATEWAY = {"name": "gateway", "pos": [0, -15.5, 0], "size": [16, 2, 12]}


def closing(t0, t1):
    return [{"prop": "maze_door", "name": "gate", "pos": [-10.6, -15.5, 0],
             "path": [[0, -10.6, -15.5, 0], [t0, -10.6, -15.5, 0], [t1, -3.7, -15.5, 0]]},
            {"prop": "maze_door", "name": "gate2", "pos": [10.6, -15.5, 0],
             "path": [[0, 10.6, -15.5, 0], [t0, 10.6, -15.5, 0], [t1, 3.7, -15.5, 0]]}]


def slab(y, x0, x1, t0, t1, name="wall"):
    return {"prop": "maze_slab", "name": name, "pos": [x0, y, 0],
            "path": [[0, x0, y, 0], [t0, x0, y, 0], [t1, x1, y, 0]]}


def gk(style="gatekeeper", x=0, y=-10, yaw=0, **kw):
    d = {"id": kw.pop("id", "gk"), "style": style, "scale": 3.2, "at": [x, y, yaw]}
    d.update(kw)
    return d


def M(on, at=0, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


B = []


def beat(text, set_, **kw):
    b = {"text": text, "set": set_, "life": [0, 0]}
    if set_ == PG:
        b["look"] = "day"
    b.update(kw)
    B.append(b)


# 0 hook: a boy runs at the great gate at sunset
beat("Ở thị trấn này,", GATE, look="dusk",
     place={"khoa": [3, 6, 180]}, props=OPEN,
     do=[{"who": "khoa", "do": "run", "to": [0, -8], "at": 0},
         {"who": "khoa", "do": "face", "face": "grin", "at": 0}],
     shots=[M("khoa", 0, "medium", "ground", 0, kick=0.12, follow=True)])
# 1 the giant maze from above
beat("có một mê cung khổng lồ.", AIR, look="aerial",
     frames=[{"name": "maze_ring", "pos": [0, 0, 0], "size": [470, 470, 36]}],
     shots=[M("prop:maze_ring", 0, "wide", "top", move="push")])
# 2 whoever walks in after dark...
beat("Ai bước vào sau khi trời tối,", GATE, look="night",
     place={"khoa": [0, -9, 0]}, props=closing("w4", "w6+0.6"), frames=[GATEWAY],
     do=[{"who": "khoa", "do": "backwards", "dist": 9, "dur": 1.8, "at": 0},
         {"who": "khoa", "do": "face", "face": "worried", "at": 0},
         {"who": "khoa", "do": "face", "face": "shock", "at": "w5"}],
     sfx=[["door_open", "w4", 0.6]],
     shots=[M("khoa", 0, "medium", "chest", 15), M("prop:gateway", "w4", "wide", "chest", 0)])
# 3 ...never comes out
beat("sẽ không bao giờ trở ra.", HALL,
     place={"khoa": [0, 3, 0]}, props=[slab(-12, -19, -4, "w1", "w3")],
     do=[{"who": "khoa", "do": "face", "face": "terror", "at": 0},
         {"who": "khoa", "do": "shock", "at": "w2"},
         {"who": "khoa", "do": "hide", "at": "w5+0.25"}],
     sfx=[["poof", "w5+0.25", 0.6]],
     shots=[M("khoa", 0, "medium", "chest", 10), M("khoa", "w4", "close", "chest", -10)])
# 4 the grown-ups warn us
beat("Người lớn dặn đi dặn lại.", GATE, props=SHUT,
     place={"ba_minh": [-4.5, -1, 55], "me_hoa": [-1.5, -4, 40], "bi": [3, 1, -55], "mit": [5.8, -1.5, -55]},
     do=[{"who": "ba_minh", "do": "point", "xy": [3, 1], "at": "w1", "face": "angry"},
         {"who": "me_hoa", "do": "point", "xy": [5.8, -1.5], "at": "w3", "face": "worried"},
         {"who": "bi", "do": "face", "face": "worried", "at": "w2"}, {"who": "mit", "do": "nod", "at": "w4"}],
     shots=[M(["ba_minh", "me_hoa"], 0, "medium", "chest", 0, world_az=True), M("me_hoa", "w3", "close")])
# 5 "Never go near the gate" (Ba Minh's own voice)
beat("Đừng bao giờ lại gần cổng mê cung.", GATE, props=SHUT, frames=[GATEWAY],
     place={"ba_minh": [-2, -3, 15]},
     do=[{"who": "ba_minh", "do": "face", "face": "talk", "at": 0},
         {"who": "ba_minh", "do": "point", "xy": [0, -15.5], "at": "w4", "face": "angry"}],
     shots=[M("ba_minh", 0, "close", "chest", 10), M("prop:gateway", "w5", "wide", "chest", 0)])
# 6 but grandpa told me a secret
beat("Nhưng ông tôi từng kể một bí mật.", ROOM,
     place={"ong": [-5.9, -3, -90], "su": [-1.5, 1.5, 0]},
     do=[{"who": "ong", "do": "sit", "on": "bed", "at": 0, "face": "smug"},
         {"who": "ong", "do": "face", "face": "talk", "at": "w3"},
         {"who": "su", "do": "face", "face": "shock", "at": "w6"},
         {"who": "su", "do": "look", "turn": -20, "at": "w5"}],
     shots=[M("ong", 0, "medium", "chest", 25), M("ong", "w4", "close", "chest", 10),
            M("su", "w6", "close", "chest", 0)])
# 7 in the maze, walk backwards (grandpa's voice)
beat("Trong mê cung, nếu đi giật lùi,", HALL,
     place={"ong": [0, 6, 0]},
     do=[{"who": "ong", "do": "backwards", "dist": 6, "dur": 2.6, "at": "w2"},
         {"who": "ong", "do": "face", "face": "sus", "at": 0}],
     shots=[M("ong", 0, "wide", "chest", 0), M("ong", "w4", "medium", "chest", 15)])
# 8 ...and the walls won't chase you
beat("các bức tường sẽ không đuổi theo mình.", HALL,
     place={"ong": [0, 0, 0]}, props=[slab(-12, -19, -8, 0, "w2")],
     do=[{"who": "ong", "do": "backwards", "dist": 4, "dur": 2.4, "at": 0},
         {"who": "ong", "do": "face", "face": "smug", "at": "w4"}],
     shots=[M("prop:wall", 0, "wide", "chest", 20), M("ong", "w4", "medium", "chest", -10)])
# 9 I'm Sú
beat("Tôi là Sú.", GATE, props=SHUT,
     place={"su": [0, 0, 0]},
     do=[{"who": "su", "do": "wave", "at": "w1"}],
     shots=[M("su", 0, "medium", "chest", 10)])
# 10 my little sister Na
beat("Tôi có một đứa em gái nhỏ tên là Na.", GATE, props=SHUT + [{"prop": "soccer_ball", "name": "ball", "pos": [4.6, 1.2, 0]}],
     place={"su": [-2.5, 0, 15], "na": [2.5, 0, -15]},
     do=[{"who": "na", "do": "hop", "at": "w8"},
         {"who": "na", "do": "wave", "at": "w8", "face": "joy"}],
     shots=[M(["su", "na"], 0, "medium", "chest", 0, world_az=True), M("na", "w7", "close", "chest", -10)])
# 11 that afternoon the ball rolls through the gate
beat("Chiều hôm đó, quả bóng của Na lăn qua cổng mê cung.", GATE, look="dusk", frames=[GATEWAY],
     props=OPEN + [{"prop": "soccer_ball", "name": "ball", "pos": [2, 0, 0],
                    "path": [[0, 2, 0, 0], ["w3", 2, 0, 0], ["w9", 0.5, -18, 720]]}],
     place={"na": [4, 2, -20]},
     do=[{"who": "na", "do": "face", "face": "shock", "at": "w5"},
         {"who": "na", "do": "point", "xy": [0, -16], "at": "w6"}],
     shots=[M("prop:ball", 0, "medium", "ground", 20), M("na", "w5", "medium", "chest", -10),
            M("prop:gateway", "w8", "wide", "chest", 0)])
# 12 Na runs after it
beat("Na chạy theo.", GATE, look="dusk", props=OPEN,
     place={"na": [4, 2, 160]},
     do=[{"who": "na", "do": "run", "to": [0.5, -14], "at": 0},
         {"who": "na", "do": "hide", "at": "w2+0.5"},
         {"who": "na", "do": "face", "face": "worried", "at": 0}],
     frames=[GATEWAY], shots=[M("prop:gateway", 0, "wide", "chest", 0)])
# 13 the sun just went down
beat("Mặt trời vừa tắt.", GATE, look="night", props=SHUT, frames=[GATEWAY],
     place={"su": [3, 2, -20]},
     do=[{"who": "su", "do": "face", "face": "worried", "at": "w2"}],
     shots=[M("prop:gateway", 0, "wide", "high", 0), M("su", "w2", "medium", "chest", -15)])
# 14 I call out loud: Na!
beat("Tôi gọi thật to. Na ơi!", GATE, look="night", props=SHUT,
     place={"su": [1, -6, 0]},
     do=[{"who": "su", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w4"},
         {"who": "su", "do": "face", "face": "talk", "at": 0}],
     shots=[M("su", 0, "medium", "chest", 10), M("su", "w4", "close", "ground", -10, punch="w4")])
# 15 nobody answers
beat("Không ai trả lời.", GATE, look="night", props=SHUT, frames=[GATEWAY],
     place={"su": [3, -8, -15]},
     do=[{"who": "su", "do": "face", "face": "sad", "at": 0}],
     shots=[M("prop:gateway", 0, "wide", "chest", 0), M("su", "w2", "close", "chest", -10)])
# 16 I stand at the gate a long time
beat("Tôi đứng trước cổng rất lâu.", GATE, look="night", props=SHUT,
     place={"su": [0, -11, 0]},
     do=[{"who": "su", "do": "face", "face": "worried", "at": 0},
         {"who": "su", "do": "pose", "pose": "arms_crossed", "at": "w3"}],
     shots=[M("su", 0, "wide", "chest", 0), M("su", "w4", "medium", "high", 20)])
# 17 then I walk in
beat("Rồi tôi bước vào.", GATE, look="night", props=OPEN,
     place={"su": [0, -10, 150]},
     do=[{"who": "su", "do": "walk", "to": [0, -20], "at": "w1"},
         {"who": "su", "do": "face", "face": "angry", "at": 0}],
     frames=[GATEWAY], shots=[M("prop:gateway", 0, "wide", "chest", 0)])
# 18 behind me the gate slowly closes
beat("Sau lưng tôi, cánh cổng từ từ đóng lại.", GATE, look="night", props=closing("w3", "w8"), frames=[GATEWAY],
     place={"su": [0, -19, 0]},
     do=[{"who": "su", "do": "face", "face": "worried", "at": 0},
         {"who": "su", "do": "face", "face": "shock", "at": "w6"}],
     sfx=[["door_open", "w3", 0.6]],
     shots=[M("su", 0, "medium", "chest", 0), M("prop:gateway", "w5", "wide", "chest", 0)])
# 19 inside, dark and cold
beat("Bên trong tối và lạnh.", HALL,
     place={"su": [0, 3, 0]},
     do=[{"who": "su", "do": "pose", "pose": "arms_crossed", "face": "worried", "at": 0},
         {"who": "su", "do": "shock", "at": "w4"}],
     shots=[M("su", 0, "wide", "high", 0), M("su", "w3", "medium", "chest", 15)])
# 20 I hear stone grinding
beat("Tôi nghe tiếng đá cọ vào nhau.", HALL,
     place={"su": [0, 2, 0]},
     do=[{"who": "su", "do": "look", "turn": 45, "at": "w1"},
         {"who": "su", "do": "look", "turn": -45, "at": "w4"},
         {"who": "su", "do": "face", "face": "terror", "at": "w2"}],
     shots=[M("su", 0, "close", "chest", 10), M("su", "w4", "medium", "ground", -20)])
# 21 the walls are moving
beat("Các bức tường đang di chuyển.", HALL,
     place={"su": [0, 3, 0]}, props=[slab(-10, -19, -3, 0, "w5")],
     do=[{"who": "su", "do": "shock", "at": "w2", "face": "scream"}],
     shots=[M("prop:wall", 0, "wide", "chest", 25), M("su", "w3", "medium", "chest", -10)])
# 22 a dead end
beat("Một ngõ cụt.", DEAD,
     place={"su": [0, 6, 0]},
     do=[{"who": "su", "do": "shock", "at": "w1"},
         {"who": "su", "do": "face", "face": "shock", "at": "w1"}],
     shots=[M("su", 0, "wide", "chest", 0)])
# 23 then another dead end
beat("Rồi thêm một ngõ cụt nữa.", DEAD,
     place={"su": [-3, 4, 15]},
     do=[{"who": "su", "do": "pose", "pose": "hands_on_head", "face": "cry", "at": "w2"}],
     shots=[M("su", 0, "wide", "high", -25), M("su", "w3", "close", "chest", 10)])
# 24 I remember grandpa's words
beat("Tôi nhớ lời ông.", DEAD,
     place={"su": [0, 4, 0]},
     do=[{"who": "su", "do": "pose", "pose": "think", "face": "sus", "at": "w1"}],
     shots=[M("su", 0, "close", "chest", 15)])
# 25 I turn around and start walking backwards
beat("Tôi quay lưng lại, và bắt đầu đi giật lùi.", HALL,
     place={"su": [0, 8, 35]},
     do=[{"who": "su", "do": "turn", "yaw": 0, "at": "w1"},
         {"who": "su", "do": "backwards", "dist": 5, "dur": 2.4, "at": "w6"},
         {"who": "su", "do": "face", "face": "worried", "at": "w5"}],
     shots=[M("su", 0, "medium", "chest", 10), M("su", "w6", "wide", "ground", -15)])
# 26 step by step
beat("Từng bước. Từng bước một.", HALL,
     place={"su": [0, 3, 0]},
     do=[{"who": "su", "do": "backwards", "dist": 2, "dur": 1.2, "at": 0},
         {"who": "su", "do": "backwards", "dist": 2, "dur": 1.2, "at": "w2"},
         {"who": "su", "do": "face", "face": "worried", "at": 0}],
     shots=[M("su", 0, "medium", "ground", 20), M("su", "w2", "close", "chest", -10)])
# 27 the walls stand still
beat("Các bức tường đứng yên.", HALL,
     place={"su": [0, -1, 0]}, props=[slab(-12, -8, -8, 0, 0.1)],
     do=[{"who": "su", "do": "face", "face": "shock", "at": 0},
         {"who": "su", "do": "face", "face": "happy", "at": "w4"}],
     shots=[M("prop:wall", 0, "wide", "chest", 20), M("su", "w3", "close", "chest", 0)])
# 28 at the end, Na curled up, holding the ball, crying
beat("Ở cuối đường, Na ngồi co ro, ôm quả bóng, khóc thút thít.", DEAD,
     place={"na": [0, 3, 0]},
     props=[{"prop": "soccer_ball", "name": "ball", "pos": [0, 4.3, 0.9]}],
     do=[{"who": "na", "do": "sit", "on": "floor", "at": 0, "face": "cry"},
         {"who": "na", "do": "pose", "pose": "hold_forward", "at": 0.3}],
     shots=[M("na", 0, "wide", "high", 0), M("na", "w5", "medium", "high", 15), M("na", "w9", "close", "high", -10)])
# 29 I hold her hand tight
beat("Tôi nắm chặt tay em.", DEAD,
     place={"na": [1.8, 3, -35], "su": [-1.8, 3.4, 35]},
     do=[{"who": "su", "do": "face", "face": "teary", "at": 0},
         {"who": "su", "do": "pose", "pose": "hold_forward", "at": "w2"},
         {"who": "na", "do": "pose", "pose": "hold_forward", "at": "w2+0.2"},
         {"who": "na", "do": "face", "face": "teary", "at": 0},
         {"who": "na", "do": "face", "face": "happy", "at": "w3"}],
     shots=[M(["su", "na"], 0, "medium", "chest", 0, world_az=True), M("na", "w3", "close", "chest", -15)])
# 30 together we walk backwards
beat("Hai anh em cùng đi giật lùi.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]},
     do=[{"who": "su", "do": "backwards", "dist": 5, "dur": 2.6, "at": 0, "face": "worried"},
         {"who": "na", "do": "backwards", "dist": 5, "dur": 2.6, "at": 0, "face": "worried"}],
     shots=[M(["su", "na"], 0, "wide", "chest", 0, world_az=True), M(["su", "na"], "w4", "medium", "ground", 15)])
# 31 then a giant shadow appears
beat("Rồi một cái bóng khổng lồ hiện ra.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]}, frames=[GK, GKF],
     turkeys=[gk(y=-30, walk=[["w2", 0, -10]], speed=3.0)],
     do=[{"who": "su", "do": "face", "face": "terror", "at": "w5"},
         {"who": "na", "do": "face", "face": "terror", "at": "w5"},
         {"who": "su", "do": "shock", "at": "w6"}],
     shots=[M(["su", "na"], 0, "wide", "ground", 0, world_az=True), M("prop:gk", "w4", "medium", "chest", 0, move="push")])
# 32 the Gatekeeper
beat("Người Gác Cổng.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]}, frames=[GK, GKF],
     turkeys=[gk()],
     shots=[M("prop:gkface", 0, "medium", "chest", 0, move="push")])
# 33 it bends down and looks at us
beat("Nó cúi xuống nhìn chúng tôi.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]}, frames=[GK, GKF],
     turkeys=[gk(pecks=["w1"])],
     do=[{"who": "su", "do": "face", "face": "terror", "at": 0},
         {"who": "na", "do": "face", "face": "scream", "at": "w2"}],
     shots=[M("prop:gk", 0, "wide", "ground", 0), M(["su", "na"], "w3", "medium", "chest", 10)])
# 34 a long time
beat("Rất lâu.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]}, frames=[GK, GKF],
     turkeys=[gk(pecks=[0])],
     do=[{"who": "su", "do": "face", "face": "terror", "at": 0}],
     shots=[M("su", 0, "close", "chest", 10), M("prop:gkface", "w1+0.6", "medium", "chest", 0)])
# 35 then it quietly steps aside
beat("Rồi nó lặng lẽ tránh sang một bên.", HALL,
     place={"su": [-2.3, 6, 0], "na": [2.3, 6, 0]}, frames=[GK, GKF],
     turkeys=[gk(walk=[["w2", 4.5, -14]], speed=1.5)],
     do=[{"who": "su", "do": "face", "face": "shock", "at": "w3"},
         {"who": "na", "do": "face", "face": "happy", "at": "w6"}],
     shots=[M("prop:gk", 0, "wide", "chest", 0), M(["su", "na"], "w5", "medium", "chest", -10)])
# 36 when we come out, it's morning
beat("Khi chúng tôi ra tới nơi, trời đã sáng.", EXIT,
     place={"su": [-6, -2, 20], "na": [1, -4, 10]},
     do=[{"who": "su", "do": "walk", "to": [-2.6, 3], "at": 0, "face": "happy"},
         {"who": "na", "do": "run", "to": [2.6, 2.5], "at": 0.2, "face": "joy"},
         {"who": "na", "do": "hop", "at": "w7"},
         {"who": "su", "do": "pose", "pose": "both_arms_up", "face": "joy", "at": "w7"}],
     shots=[M("na", 0, "medium", "chest", 0, follow=True), M(["su", "na"], "w6", "wide", "chest", 0, world_az=True)])
# 37 since then Na never plays ball near the maze
beat("Từ hôm đó, Na không bao giờ đá bóng gần mê cung nữa.", PG,
     place={"na": [0, 2, 0], "su": [-5, 1, 30]},
     props=[{"prop": "soccer_ball", "name": "ball", "pos": [1.2, 3.4, 0],
             "path": [[0, 1.2, 3.4, 0], ["w7", 1.2, 3.4, 0], ["w8", 6, 6, 540]]}],
     do=[{"who": "na", "do": "jump", "dx": 0.6, "dy": 0.8, "height": 0.6, "at": "w6"},
         {"who": "na", "do": "face", "face": "joy", "at": 0}],
     shots=[M("na", 0, "medium", "chest", 15), M("prop:ball", "w7", "medium", "ground", -10)])
# 38 she only kicks it... backwards
beat("Na chỉ đá bóng… giật lùi.", PG,
     place={"na": [0, 4, 0], "su": [-5, 2, 30]},
     props=[{"prop": "soccer_ball", "name": "ball", "pos": [0, 5.4, 0],
             "path": [[0, 0, 5.4, 0], ["w3", 0, 5.4, 0], ["w4+0.6", 0, -2, -540]]}],
     do=[{"who": "na", "do": "backwards", "dist": 4, "dur": 1.6, "at": "w3", "face": "grin"},
         {"who": "su", "do": "face", "face": "joy", "at": "w4"}],
     shots=[M("na", 0, "medium", "chest", 10), M(["na", "su"], "w4", "wide", "chest", 0, world_az=True)])

plan = {"cast": {"su": "su", "na": "na", "ong": "ong_noi", "ba_minh": "ba_minh", "me_hoa": "me_hoa", "bi": "bi",
                 "mit": "mit", "khoa": "khoa"},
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
