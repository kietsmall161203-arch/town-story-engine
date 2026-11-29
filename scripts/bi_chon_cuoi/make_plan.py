import json, sys

OUT = "/home/user/town-story-engine/bounce/clips/bi_chon_cuoi/plan.json"
PG = "playground"
DAY = {"look": "day"}
GK = {"name": "gk", "pos": [0, -10, 0], "size": [12.8, 8, 23.7]}            # the Gatekeeper's body (scale 3.2)
GKF = {"name": "gkface", "pos": [0, -4.2, 16.0], "size": [7.7, 6.4, 6.4]}   # its face
DOORS_SHUT = [{"prop": "maze_door", "name": "gate", "pos": [-3.7, -15.5, 0]},
              {"prop": "maze_door", "name": "gate2", "pos": [3.7, -15.5, 0]}]

B = []


def beat(text, set_, **kw):
    b = {"text": text, "set": set_}
    if set_ == PG:
        b.update(DAY)
    b.update(kw)
    B.append(b)


def gk(style="gatekeeper", x=0, y=-10, yaw=0, **kw):
    d = {"id": kw.pop("id", "gk"), "style": style, "scale": 3.2, "at": [x, y, yaw]}
    d.update(kw)
    return d


# 0 hook: the last kid runs, gets pointed at, and the ground swallows him
beat("Ở thị trấn này, ai bị chọn cuối sẽ bị đất nuốt.", PG,
     place={"theo": [0, 1.5, 0], "bao": [-6, 0, 25]},
     do=[{"who": "theo", "do": "face", "face": "terror", "at": 0},
         {"who": "theo", "do": "sink", "to": 2.6, "slam": True, "at": 0.12, "dur": 0.2},
         {"who": "bao", "do": "point", "xy": [0, 1.5], "at": 0.1, "face": "smug"},
         {"who": "theo", "do": "pose", "pose": "both_arms_up", "face": "scream", "at": "w4"},
         {"who": "theo", "do": "sink", "to": 4.0, "at": "w7", "dur": 0.4},
         {"who": "theo", "do": "sink", "to": 7.5, "at": "w10", "dur": 0.45}],
     shots=[{"at": 0, "on": "theo", "size": "medium", "height": "ground", "az": 10, "kick": 0.15},
            {"at": "w4", "on": ["theo", "bao"], "size": "wide", "height": "chest", "az": -10},
            {"at": "w8", "on": "theo", "size": "close", "height": "high", "az": 0, "punch": "w10"}],
     life=[0, 2])
# 1 two captains pick
beat("Giờ ra chơi, hai đội trưởng chọn người.", PG,
     place={"bao": [-6, 0, 20], "kai": [6, 0, -20], "ben": [-3.2, 2.5, 0], "theo": [0, 4, 0], "lily": [3.2, 2.5, 0]},
     do=[{"who": "bao", "do": "point", "xy": [-3.2, 2.5], "at": "w3", "face": "smug"},
         {"who": "ben", "do": "hop", "at": "w4"},
         {"who": "ben", "do": "face", "face": "joy", "at": "w4"},
         {"who": "kai", "do": "point", "xy": [3.2, 2.5], "at": "w6", "face": "happy"},
         {"who": "lily", "do": "hop", "at": "w7"},
         {"who": "lily", "do": "face", "face": "joy", "at": "w7"},
         {"who": "theo", "do": "face", "face": "worried", "at": "w5"}],
     shots=[{"at": 0, "on": ["bao", "kai"], "size": "wide", "height": "chest", "az": 0, "world_az": True},
            {"at": "w6", "on": "theo", "size": "medium", "height": "chest", "az": 0}],
     life=[0, 2])
# 2a the last one sinks
beat("Đứa cuối cùng chìm xuống đất,", PG,
     place={"theo": [0, 1.5, 0]},
     do=[{"who": "theo", "do": "face", "face": "cry", "at": 0},
         {"who": "theo", "do": "sink", "to": 7.5, "at": "w3", "dur": 0.7}],
     shots=[{"at": 0, "on": "theo", "size": "medium", "height": "high", "az": 0}],
     life=[0, 2])
# 2b ...and drops into the maze
beat("rơi thẳng vào mê cung.", "maze_hall",
     place={"theo": [0, 3, 0]},
     do=[{"who": "theo", "do": "show", "at": "w2-0.4"},
         {"who": "theo", "do": "drop", "height": 7, "time": 0.4, "at": "w2", "face": "dizzy"}],
     shots=[{"at": 0, "on": "theo", "size": "wide", "height": "chest", "az": 0, "kick": "w2"}])
# 3 the Gatekeeper
beat("Trong mê cung có Người Gác Cổng, cao bằng ba cái nhà.", "maze_hall",
     place={"theo": [0, 4, 0]},
     turkeys=[gk(walk=[["w3", 0, -7]], speed=3.0)],
     frames=[GK, GKF],
     do=[{"who": "theo", "do": "face", "face": "terror", "at": 0},
         {"who": "theo", "do": "backwards", "dist": 3, "dur": 1.4, "at": "w4"},
         {"who": "theo", "do": "shock", "at": "w4"}],
     shots=[{"at": 0, "on": "theo", "size": "wide", "height": "ground", "az": 0, "world_az": True},
            {"at": "w4", "on": "prop:gk", "size": "medium", "height": "chest", "az": 0, "move": "push"},
            {"at": "w8", "on": "theo", "size": "close", "height": "chest", "az": 15}])
# 4 old Bảy, lost since 1987
beat("Ông Bảy lạc trong đó từ năm 1987.", "maze_deadend",
     place={"bay": [0, 4, 0]},
     do=[{"who": "bay", "do": "face", "face": "dizzy", "at": 0},
         {"who": "bay", "do": "wave", "at": "w2", "face": "happy"}],
     signs=[{"text": "1987", "over": "bay", "show": "w5", "z": 7.2}])
# 5 and me?
beat("Còn tôi?", PG, place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "face", "face": "worried", "at": 0},
         {"who": "su", "do": "pose", "pose": "shrug", "at": 0.1}],
     life=[0, 2])
# 6 I'm Sú, always picked last
beat("Tôi là Sú, đứa luôn bị chọn cuối.", PG,
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "wave", "at": "w1", "face": "happy"},
         {"who": "su", "do": "face", "face": "cry", "at": "w6"},
         {"who": "su", "do": "pose", "pose": "shrug", "at": "w6"}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "chest", "az": 10},
            {"at": "w5", "on": "su", "size": "close", "height": "chest", "az": -10}],
     life=[0, 2])
# 7 ninety-nine times (starts to sink)
beat("Chín mươi chín lần liền.", PG,
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "face", "face": "cry", "at": 0},
         {"who": "su", "do": "sink", "to": 2.0, "at": "w1", "dur": 0.9}],
     signs=[{"text": "99", "over": "su", "show": "w0"}],
     life=[0, 2])
# 8 Bông runs in and hugs me
beat("Nhưng lần nào Bông, bạn thân tôi, cũng chạy tới ôm chặt tôi.", PG,
     place={"su": [0, 1.5, 0, 2.0], "bong": [-10, 1.5, -70]},
     do=[{"who": "su", "do": "face", "face": "terror", "at": 0},
         {"who": "su", "do": "sink", "to": 3.0, "at": "w2", "dur": 1.0},
         {"who": "bong", "do": "wave", "at": "w3", "face": "happy"},
         {"who": "bong", "do": "run", "to": [-2.4, 1.5], "at": "w7"},
         {"who": "bong", "do": "hug", "to": "su", "at": "w10", "until": "w12+2"},
         {"who": "su", "do": "sink", "to": 0.0, "at": "w11", "dur": 0.5}],
     life=[0, 2])
# 9 a hug stops the ground
beat("Vì ai được ôm chặt thì đất không nuốt được.", PG,
     place={"su": [1.2, 1.5, -25], "bong": [-1.2, 1.5, 25]},
     do=[{"who": "bong", "do": "hug", "to": "su", "at": 0, "until": "w9+2", "face": "joy"},
         {"who": "su", "do": "face", "face": "joy", "at": "w6"},
         {"who": "su", "do": "hop", "at": "w7"}],
     sfx=[["sparkle", "w6", 0.5]],
     life=[0, 2])
# 10 one more rule
beat("À, còn một luật nữa.", "maze_gate",
     place={"su": [0, 0, 0]},
     props=DOORS_SHUT,
     do=[{"who": "su", "do": "pose", "pose": "think", "at": "w1", "face": "smug"}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "chest", "az": 15}],
     life=[0, 2])
# 11 the 100th-time rule: the Gatekeeper bows
beat("Ai bị chọn cuối đủ một trăm lần, Người Gác Cổng phải nghe lời người đó.", "maze_hall",
     place={"milo": [0, 4, 0]},
     turkeys=[gk(pecks=["w12"])],
     frames=[GK, GKF],
     signs=[{"text": "100", "over": "milo", "show": "w4"}],
     do=[{"who": "milo", "do": "face", "face": "smug", "at": "w4"},
         {"who": "milo", "do": "point", "xy": [0, -10], "at": "w11"}],
     shots=[{"at": 0, "on": "milo", "size": "medium", "height": "chest", "az": 0},
            {"at": "w8", "on": "milo", "size": "wide", "height": "ground", "az": 0, "world_az": True},
            {"at": "w12", "on": "prop:gk", "size": "medium", "height": "chest", "az": 0, "move": "push"}])
# 12 that day, Bảo was captain
beat("Hôm đó, Bảo làm đội trưởng.", PG,
     place={"bao": [0, 1.5, 0]},
     do=[{"who": "bao", "do": "pose", "pose": "hips", "face": "smug", "at": "w2"}],
     shots=[{"at": 0, "on": "bao", "size": "medium", "height": "ground", "az": 10}],
     life=[0, 2])
# 13 Bảo hates Bông
beat("Bảo ghét Bông.", PG,
     place={"bao": [-3, 1.5, 20], "bong": [3, 1.5, -20]},
     do=[{"who": "bao", "do": "face", "face": "angry", "at": 0},
         {"who": "bao", "do": "point", "xy": [3, 1.5], "at": "w1"},
         {"who": "bong", "do": "face", "face": "worried", "at": "w2"}],
     shots=[{"at": 0, "on": ["bao", "bong"], "size": "medium", "height": "chest", "az": 0, "world_az": True}],
     life=[0, 2])
# 14 so he picks me first
beat("Nên Bảo chọn tôi đầu tiên.", PG,
     place={"bao": [-4, 1, 20], "su": [3, 1.5, -15]},
     do=[{"who": "bao", "do": "point", "xy": [3, 1.5], "at": "w2", "face": "smug"},
         {"who": "su", "do": "shock", "at": "w3"}],
     shots=[{"at": 0, "on": "bao", "size": "medium", "height": "chest", "az": 0},
            {"at": "w3", "on": "su", "size": "medium", "height": "chest", "az": 0}],
     life=[0, 2])
# 15 then everyone else, except Bông
beat("Rồi chọn hết mọi người, trừ Bông.", PG,
     place={"bao": [-6, 0, 30], "bong": [6, 2, -20]},
     followers=[{"leader": "bao", "n": 12, "cols": 4, "gap": 3.8, "back": 3.4, "row": 3.8, "appear": "w1", "appear_step": 0.06}],
     do=[{"who": "bao", "do": "point", "xy": [-6, 8], "at": "w1", "face": "smug"},
         {"who": "bong", "do": "face", "face": "cry", "at": "w5"}],
     shots=[{"at": 0, "on": "bao", "size": "wide", "height": "high", "az": 0},
            {"at": "w5", "on": "bong", "size": "medium", "height": "chest", "az": 0}],
     life=[0, 0])
# 16 the ground cracks under Bông
beat("Đất nứt ra dưới chân Bông.", PG,
     place={"bong": [0, 1.5, 0]},
     do=[{"who": "bong", "do": "sink", "to": 1.2, "slam": True, "at": "w0", "dur": 0.25},
         {"who": "bong", "do": "face", "face": "scream", "at": "w1"},
         {"who": "bong", "do": "sink", "to": 3.0, "at": "w3", "dur": 0.8}],
     life=[0, 2])
# 17 I rush in, one second too late
beat("Tôi lao tới, nhưng chậm một giây.", PG,
     place={"bong": [2.5, 1.5, 0, 3.0], "su": [-10, 3, -70]},
     do=[{"who": "su", "do": "run", "to": [-1.5, 2], "at": 0, "stop": True},
         {"who": "su", "do": "face", "face": "terror", "at": 0},
         {"who": "bong", "do": "face", "face": "scream", "at": 0},
         {"who": "bong", "do": "sink", "to": 7.5, "at": "w3", "dur": 0.4},
         {"who": "su", "do": "face", "face": "cry", "at": "w4"},
         {"who": "su", "do": "turn", "yaw": 0, "at": "w4"}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "chest", "az": 0, "follow": True},
            {"at": "w3", "on": "bong", "size": "medium", "height": "high", "az": 0},
            {"at": "w5", "on": "su", "size": "close", "height": "chest", "az": 0}],
     life=[0, 2])
# 18 Bông drops into the maze
beat("Bông rơi xuống mê cung.", "maze_hall",
     place={"bong": [0, 3, 0]},
     do=[{"who": "bong", "do": "show", "at": "w2-0.35"},
         {"who": "bong", "do": "drop", "height": 6, "time": 0.35, "at": "w2", "face": "dizzy"}])
# 19 I climb the maze wall
beat("Tôi trèo lên tường mê cung.", "maze_gate",
     place={"su": [5, -12.5, 0]},
     props=DOORS_SHUT,
     do=[{"who": "su", "do": "face", "face": "angry", "at": 0},
         {"who": "su", "do": "jump", "at": "w0"},
         {"who": "su", "do": "fly", "h": 5, "dur": 0.9, "at": "w2"}],
     shots=[{"at": 0, "on": "su", "size": "wide", "height": "ground", "az": 0},
            {"at": "w2", "on": "su", "size": "wide", "height": "chest", "az": 20}],
     life=[0, 2])
# 20a the Gatekeeper flicks me
beat("Người Gác Cổng búng một cái,", "maze_gate",
     place={"su": [5, -6, -20]},
     flying={"su": 5},
     props=DOORS_SHUT,
     turkeys=[gk("gatekeeper:reach:red", 0, -9, 0)],
     frames=[dict(GK, pos=[0, -9, 0]), dict(GKF, pos=[0, -3.2, 16.0])],
     do=[{"who": "su", "do": "face", "face": "terror", "at": 0},
         {"who": "su", "do": "fly", "h": 45, "dur": 0.45, "at": "w3"},
         {"who": "su", "do": "face", "face": "scream", "at": "w3"},
         {"who": "su", "do": "hide", "at": "w3+0.3"}],
     sfx=[["whoosh", "w3", 0.8], ["thud", "w3", 0.6]],
     shots=[{"at": 0, "on": "prop:gk", "size": "wide", "height": "ground", "az": 0, "move": "push"},
            {"at": "w3-0.1", "on": "prop:gk", "size": "wide", "height": "chest", "az": 25, "punch": "w3"}],
     life=[0, 2])
# 20b ...straight home
beat("tôi bay thẳng về nhà.", "driveway",
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "show", "at": "w4-0.35"},
         {"who": "su", "do": "drop", "height": 6, "time": 0.35, "at": "w4", "face": "dizzy"}],
     life=[0, 0])
# 21 crying in bed
beat("Tôi nằm khóc trên giường.", "bedroom",
     place={"su": [-6, -1, 0]},
     do=[{"who": "su", "do": "lie", "on": "bed", "face": "cry", "at": 0}],
     life=[0, 0])
# 22 then I remember
beat("Rồi tôi chợt nhớ ra.", "bedroom",
     place={"su": [-6, -1, 0]},
     do=[{"who": "su", "do": "sit", "on": "bed", "at": 0, "face": "sad"},
         {"who": "su", "do": "shock", "at": "w2"}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "chest", "az": 0, "pose_at": "w1"}],
     life=[0, 0])
# 23 ninety-nine times
beat("Chín mươi chín lần.", "bedroom",
     place={"su": [-3, 0, 0]},
     do=[{"who": "su", "do": "face", "face": "shock", "at": 0},
         {"who": "su", "do": "pose", "pose": "hands_on_head", "at": "w1"}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "chest", "az": 0}],
     signs=[{"text": "99", "over": "su", "show": "w0"}],
     life=[0, 0])
# 24 just one more
beat("Chỉ thiếu đúng một lần.", "bedroom",
     place={"su": [-3, 0, 0]},
     do=[{"who": "su", "do": "face", "face": "joy", "at": "w2"},
         {"who": "su", "do": "hop", "at": "w3"}],
     signs=[{"text": "99 + 1", "over": "su", "show": "w0"}],
     life=[0, 0])
# 25 next morning: I beg Bảo not to pick me
beat("Sáng hôm sau, tôi xin Bảo đừng chọn tôi.", PG,
     place={"su": [2.5, 1.5, -20], "bao": [-2.5, 1.5, 20]},
     do=[{"who": "su", "do": "pose", "pose": "hands_on_face", "face": "worried", "at": "w3"},
         {"who": "bao", "do": "face", "face": "smug", "at": "w5"}],
     shots=[{"at": 0, "on": ["su", "bao"], "size": "medium", "height": "chest", "az": 0, "world_az": True},
            {"at": "w5", "on": "bao", "size": "close", "height": "chest", "az": 0}],
     life=[0, 2])
# 26 Bảo laughs and picks the whole school
beat("Bảo cười, chọn cả trường.", PG,
     place={"bao": [-5, 0, 10], "su": [6, 2, -10]},
     followers=[{"leader": "bao", "n": 16, "cols": 4, "gap": 3.8, "back": 3.4, "row": 3.8, "appear": "w2", "appear_step": 0.03}],
     do=[{"who": "bao", "do": "face", "face": "joy", "at": 0},
         {"who": "bao", "do": "point", "xy": [-5, 8], "at": "w2"},
         {"who": "su", "do": "face", "face": "smug", "at": "w3"}],
     life=[0, 0])
# 27 only me left
beat("Còn lại mình tôi.", PG,
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "face", "face": "smug", "at": 0},
         {"who": "su", "do": "look", "turn": -25, "at": "w1"}],
     life=[0, 0])
# 28 the hundredth time
beat("Lần thứ một trăm.", PG,
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "face", "face": "joy", "at": "w2"}],
     signs=[{"text": "100", "over": "su", "show": "w2", "color": "#22c55e"}],
     sfx=[["sparkle", "w2", 0.6]],
     life=[0, 0])
# 29 the ground swallows me
beat("Đất nuốt tôi.", PG,
     place={"su": [0, 1.5, 0]},
     do=[{"who": "su", "do": "face", "face": "joy", "at": 0},
         {"who": "su", "do": "sink", "to": 7.5, "slam": True, "at": "w0", "dur": 0.5}],
     shots=[{"at": 0, "on": "su", "size": "medium", "height": "high", "az": 0}],
     life=[0, 0])
# 30 I land in front of the Gatekeeper
beat("Tôi rơi xuống trước mặt Người Gác Cổng.", "maze_hall",
     place={"su": [0, 4, 0]},
     turkeys=[gk("gatekeeper:red")],
     frames=[GK, GKF],
     do=[{"who": "su", "do": "show", "at": "w2-0.25"},
         {"who": "su", "do": "drop", "height": 5, "time": 0.25, "at": "w2", "face": "dizzy"},
         {"who": "su", "do": "get_up", "at": "w4"}],
     shots=[{"at": 0, "on": "su", "size": "wide", "height": "ground", "az": 0, "world_az": True},
            {"at": "w5", "on": "prop:gk", "size": "medium", "height": "chest", "az": 0}])
# 31 it roars, then bows
beat("Nó gầm lên, rồi cúi đầu.", "maze_hall",
     place={"su": [0, 4, 0]},
     turkeys=[gk("gatekeeper:reach:red", hide="w3"), gk("gatekeeper", id="gk2", show="w3", pecks=["w3+0.1"])],
     frames=[GK, GKF],
     do=[{"who": "su", "do": "face", "face": "terror", "at": 0},
         {"who": "su", "do": "face", "face": "smug", "at": "w4"}],
     sfx=[["thud", "w0", 0.9], ["rise", "w3", 0.4]],
     shots=[{"at": 0, "on": "prop:gkface", "size": "medium", "height": "chest", "az": 0, "punch": "w1"},
            {"at": "w3", "on": "su", "size": "wide", "height": "ground", "az": 0, "world_az": True}])
# 32 I shout: open the gate!
beat("Tôi hét: \"Mở cổng ra!\"", "maze_gate",
     place={"su": [-4, -7, 25]},
     props=DOORS_SHUT,
     do=[{"who": "su", "do": "point", "xy": [0, -15.5], "at": "w1", "face": "scream"}],
     life=[0, 0])
# 33 the gate opens
beat("Cổng mở.", "maze_gate",
     place={"su": [-4, -6, 25]},
     props=[{"prop": "maze_door", "name": "gate", "pos": [-3.7, -15.5, 0],
             "path": [[0, -3.7, -15.5, 0], ["w1", -3.7, -15.5, 0], ["w1+0.4", -10.6, -15.5, 0]]},
            {"prop": "maze_door", "name": "gate2", "pos": [3.7, -15.5, 0],
             "path": [[0, 3.7, -15.5, 0], ["w1", 3.7, -15.5, 0], ["w1+0.4", 10.6, -15.5, 0]]}],
     sfx=[["door_open", "w1", 0.8]],
     shots=[{"at": 0, "on": "prop:gate", "size": "wide", "height": "chest", "az": 0}],
     life=[0, 0])
# 34 Bông runs out and hugs me
beat("Bông chạy ra ôm tôi.", "maze_exit",
     place={"su": [1, 3, -30], "bong": [-7, -3, -60]},
     do=[{"who": "bong", "do": "run", "to": [-1.2, 2.5], "at": 0},
         {"who": "bong", "do": "face", "face": "joy", "at": 0},
         {"who": "bong", "do": "hug", "to": "su", "at": "w3", "face": "joy"}])
# 35 old Bảy runs out too, after 39 years
beat("Ông Bảy cũng chạy ra, sau ba mươi chín năm.", "maze_exit",
     place={"bay": [8, -3, 40], "su": [-2, 4, 0], "bong": [-5.4, 4, 10]},
     do=[{"who": "bay", "do": "run", "to": [3, 3], "at": 0},
         {"who": "bay", "do": "face", "face": "joy", "at": 0},
         {"who": "bay", "do": "hop", "at": "w6"},
         {"who": "bay", "do": "turn", "yaw": 0, "at": "w4"}],
     shots=[{"at": 0, "on": "bay", "size": "medium", "height": "chest", "az": 0, "follow": True},
            {"at": "w5", "on": ["bay", "su", "bong"], "size": "wide", "height": "chest", "az": 0, "world_az": True}],
     signs=[{"text": "39", "over": "bay", "show": "w6"}])
# 36 and who got picked last today? Bảo.
beat("Còn đứa bị chọn cuối hôm nay? Bảo.", PG,
     place={"bao": [0, 3, 0], "su": [-5.5, -1, -30], "bong": [5.5, -1, 30]},
     do=[{"who": "bao", "do": "face", "face": "worried", "at": 0},
         {"who": "su", "do": "point", "xy": [0, 3], "at": "w3", "face": "smug"},
         {"who": "bong", "do": "point", "xy": [0, 3], "at": "w4", "face": "smug"},
         {"who": "bao", "do": "face", "face": "scream", "at": "w6"},
         {"who": "bao", "do": "sink", "to": 2.0, "slam": True, "at": "w7-0.1", "dur": 0.25}],
     life=[0, 2])


def M(on, at=0, size="medium", height="chest", az=0, **kw):
    d = {"at": at, "on": on, "size": size, "height": height, "az": az}
    d.update(kw)
    return d


SHOTS = {
    0: [M("theo", 0, height="ground", az=10, kick=0.15), M("bao", "w4", az=0), M("theo", "w8", "close", "high", punch="w10")],
    1: [M("theo", 0, "wide", world_az=True), M("bao", "w3", "close"), M("lily", "w6"), ],
    3: [M("theo", 0, "wide", "high")],
    5: [M("bay", 0), M("bay", "w5", "close")],
    8: [M("su", 0)],
    9: [M("su", 0, height="high"), M("bong", "w3"), M("su", "w10")],
    10: [M("bong", 0, world_az=True), M("su", "w6", az=-10)],
    14: [M("bao", 0, "close"), M("bong", "w2")],
    16: [M("bao", 0), M("bong", "w5")],
    17: [M("bong", 0, height="high")],
    19: [M("bong", 0, "wide", "high")],
    20: [M("su", 0), M("su", "w2", "wide")],
    21: [M("prop:gk", 0, move="push"), M("prop:gkface", "w3", punch="w3")],
    22: [M("su", 0)],
    26: [M("su", 0)],
    27: [M("su", 0), M("bao", "w5", "close")],
    28: [M("bao", 0), M("su", "w3", "close")],
    29: [M("su", 0)],
    32: [M("su", 0, "wide", world_az=True), M("prop:gk", "w5")],
    35: [M("prop:gateway", 0)],
    36: [M("bong", 0, follow=True), M("bong", "w3", world_az=True)],
    37: [M("bay", 0, follow=True), M("bay", "w5", world_az=True)],
    38: [M("bao", 0, "close"), M("su", "w3"), M("bao", "w6", height="high")],
}
for k, v in SHOTS.items():
    B[k]["shots"] = v
for b in B:
    for sg in b.get("signs", []):
        if "over" in sg:
            sg.setdefault("z", 7.8)
B[35].setdefault("frames", []).append({"name": "gateway", "pos": [0, -15.5, 0], "size": [16, 2, 12]})

plan = {"cast": {"su": "red", "bong": "nora", "bao": "jax", "bay": "gary", "theo": "theo", "kai": "kai",
                 "ben": "ben", "lily": "lily", "milo": "milo"},
        "belly": False,
        "beats": B}
# sanity: beat words == script words
script = open("/home/user/town-story-engine/bounce/clips/bi_chon_cuoi/script.txt", encoding="utf8").read().split()
words = [w for b in B for w in b["text"].split()]
if words != script:
    for k, (a, b) in enumerate(zip(words, script)):
        if a != b:
            sys.exit("word mismatch at %d: %r vs %r" % (k, a, b))
    sys.exit("length mismatch %d vs %d" % (len(words), len(script)))
json.dump(plan, open(OUT, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("beats", len(B))
