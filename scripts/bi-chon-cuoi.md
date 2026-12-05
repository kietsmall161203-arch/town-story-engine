# Bị Chọn CUỐI
length: 55-60 s | words: 255 (tiếng Việt, đếm theo tiếng; "1987" đọc thành 8 tiếng -> khoảng 263 tiếng khi đọc)
language: Vietnamese (giọng miễn phí gợi ý: edge vi-VN-NamMinhNeural)
rule: Ở thị trấn này, ai bị chọn cuối sẽ bị đất nuốt (rơi vào mê cung mãi mãi).
loophole: Ai bị chọn cuối đủ 100 lần thì Người Gác Cổng phải nghe lời -> "tôi" cố tình bị chọn cuối lần thứ 100 và ra lệnh mở cổng.
cast: Tôi = Sú (red), Bông (nora, bạn thân), Bảo (jax, đội trưởng xấu tính), Người Gác Cổng (gatekeeper), ông Bảy (gary)
score: 21/22

## Script
Ở thị trấn này, ai bị chọn cuối sẽ bị đất nuốt. Giờ ra chơi, hai đội trưởng chọn người. Đứa cuối cùng chìm xuống đất, rơi thẳng vào mê cung. Trong mê cung có Người Gác Cổng, cao bằng ba cái nhà. Ông Bảy lạc trong đó từ năm 1987. Còn tôi? Tôi là Sú, đứa luôn bị chọn cuối. Chín mươi chín lần liền. Nhưng lần nào Bông, bạn thân tôi, cũng chạy tới ôm chặt tôi. Vì ai được ôm chặt thì đất không nuốt được. À, còn một luật nữa. Ai bị chọn cuối đủ một trăm lần, Người Gác Cổng phải nghe lời người đó. Hôm đó, Bảo làm đội trưởng. Bảo ghét Bông. Nên Bảo chọn tôi đầu tiên. Rồi chọn hết mọi người, trừ Bông. Đất nứt ra dưới chân Bông. Tôi lao tới, nhưng chậm một giây. Bông rơi xuống mê cung. Tôi trèo lên tường mê cung. Người Gác Cổng búng một cái, tôi bay thẳng về nhà. Tôi nằm khóc trên giường. Rồi tôi chợt nhớ ra. Chín mươi chín lần. Chỉ thiếu đúng một lần. Sáng hôm sau, tôi xin Bảo đừng chọn tôi. Bảo cười, chọn cả trường. Còn lại mình tôi. Lần thứ một trăm. Đất nuốt tôi. Tôi rơi xuống trước mặt Người Gác Cổng. Nó gầm lên, rồi cúi đầu. Tôi hét: "Mở cổng ra!" Cổng mở. Bông chạy ra ôm tôi. Ông Bảy cũng chạy ra, sau ba mươi chín năm. Còn đứa bị chọn cuối hôm nay? Bảo.

## Pictures
| sentence | objects | places | actions | engine has it? |
|---|---|---|---|---|
| Ở thị trấn này, ai bị chọn cuối sẽ bị đất nuốt. | pit in the ground | playground (day) | kid sinks into the floor fast, scream face | yes (sink + pit) |
| Giờ ra chơi, hai đội trưởng chọn người. | crowd of kids | playground | two captains point, kids step out one by one | yes (crowd leave/point) |
| Đứa cuối cùng chìm xuống đất, rơi thẳng vào mê cung. | pit | playground -> maze_hall | sink, then drop from the sky into the maze | yes |
| Trong mê cung có Người Gác Cổng, cao bằng ba cái nhà. | Gatekeeper (scale 3.2) | maze_hall (night) | Gatekeeper walks, kid looks up, shock | yes |
| Ông Bảy lạc trong đó từ năm 1987. | sign "1987" | maze_deadend | ông Bảy (gary) waves, dizzy | yes (gary, sign) |
| Còn tôi? Tôi là Sú, đứa luôn bị chọn cuối. | crowd | playground | I stand alone, cry face | yes |
| Chín mươi chín lần liền. | counter "99" | playground | counter ticks up | yes (counter) |
| Nhưng lần nào Bông... cũng chạy tới ôm chặt tôi. | | playground | I start sinking, Bông runs in and hugs, I rise | yes (sink, hug) |
| Vì ai được ôm chặt thì đất không nuốt được. | pit closes | playground | hug, sparkle, joy | yes |
| À, còn một luật nữa. Ai bị chọn cuối đủ 100 lần... | counter "100", Gatekeeper | maze_gate | Gatekeeper bows (pecks) | yes |
| Hôm đó, Bảo làm đội trưởng. Bảo ghét Bông. | | playground | Bảo points, angry face at Bông | yes |
| Nên Bảo chọn tôi đầu tiên. Rồi chọn hết mọi người, trừ Bông. | crowd | playground | crowd leaves one by one, Bông left alone | yes |
| Đất nứt ra dưới chân Bông. Tôi lao tới, nhưng chậm một giây. Bông rơi xuống mê cung. | pit | playground -> maze_hall | Bông sinks, I run, reach, miss; Bông drops in maze | yes |
| Tôi trèo lên tường mê cung. | maze wall | maze_gate | I climb/fly up the wall | yes (fly up along the wall) |
| Người Gác Cổng búng một cái, tôi bay thẳng về nhà. | Gatekeeper (reach) | maze_gate -> house driveway | flick, I launch, fall into driveway | yes (launch, drop) |
| Tôi nằm khóc trên giường. Rồi tôi chợt nhớ ra. | bed | bedroom | sleep pose, cry, then shock face | yes |
| Chín mươi chín lần. Chỉ thiếu đúng một lần. | counter "99" | bedroom | counter, joy face | yes |
| Sáng hôm sau, tôi xin Bảo đừng chọn tôi. Bảo cười, chọn cả trường. | crowd | playground | I wave to Bảo, Bảo laughs, crowd leaves | yes |
| Còn lại mình tôi. Lần thứ một trăm. Đất nuốt tôi. | counter "100", pit | playground | I sink, smile | yes |
| Tôi rơi xuống trước mặt Người Gác Cổng. Nó gầm lên, rồi cúi đầu. | Gatekeeper (red eyes -> normal) | maze_hall | drop from sky, Gatekeeper leans down (pecks) | yes |
| Tôi hét: "Mở cổng ra!" Cổng mở. | maze_door | maze_gate | I point, gate leaves slide open | yes |
| Bông chạy ra ôm tôi. Ông Bảy cũng chạy ra, sau 39 năm. | | maze_exit (sunrise) | Bông runs, hug; ông Bảy runs out, joy | yes |
| Còn đứa bị chọn cuối hôm nay? Bảo. | pit | playground | Bảo sinks, scream face (same shot as the hook) | yes |

Note for staging: the line-check word list (picture_words.json) is English, so check the Vietnamese lines by eye
against this table (or use the dub flow in bounce/tools/dub.py with English beat text for the checks).
