Write what worked on your published videos here (views, retention). Claude reads it before writing new scripts.

## Sở thích của bạn (user preferences)
- Viết lời kể bằng tiếng Việt.
- Dùng tên nhân vật tiếng Việt.
- Nhân vật chính (người kể, "tôi") LUÔN tên là **Sú**.

## Sú's look (channel mascot)
- Sú is the character **`su`** (cast name). Black bowl-cut hair with spikes, cheeky face (one squinting eye, one big
  round eye, grin with tongue out), teal shirt with a yellow stripe and white buttons, jeans.
- Built by hand: `python tools/make_su.py` (no Roblox needed). Channel pictures: `python tools/su_portrait.py`
  -> `assets/channel/su_portrait.png` (profile picture) and `assets/channel/su_full.png`.
- In every video, cast Sú as `"su"`. His own face shows when a beat sets no expression.

## Vietnamese cast (made 2026-12-04)
- Prefer the Vietnamese characters from `python tools/make_vn_cast.py` for everyone except Sú: na (Sú's little
  sister), bi, tun, mit, tuan, khoa, hung, linh, thao, ba_minh, me_hoa, co_thu, chu_nam, co_lan, anh_duc, chi_mai,
  chu_bao, ong_noi, ba_noi, ba_ngoai, ong_ngoai. Each has age-matched expression faces.
- The user likes emotional, suspenseful narration that is easy to follow (short sentences).
- 2026-12-05 feedback on "Đừng Vào Mê Cung": pauses were too long; a slightly faster rhythm is better. Aim for
  ~3.6-3.8 syllables/s, short pauses (gap 0.25 s between voice parts, max pause 0.5 s), fewer [pause] tags.

## Voices: one ElevenLabs voice per character (2026-12-04)
- `audio_tools/cast_voices.json` lists each character's ElevenLabs voice (Sú = Ngoc Cuong, the user's narrator).
- Claude makes them with the ElevenLabs connector (model eleven_v4, audio tags like [slowly] [whispers] [nervous]):
  one part per speaker, saved as `<clip>/audio/parts/1_su.mp3, 2_ba_minh.mp3 ...`, then
  `python audio_tools/assemble_voices.py <clip>` -> vo_raw.wav, and
  `python audio_tools/assemble_voices.py <clip> 0.25` and `python bounce/tools/vo_prep.py <clip> <clip>/script.txt <target> 0.5`
  (short pauses, per the user's 2026-12-05 feedback).
- The session environment "town-story-engine" allows downloads from elevenlabsusercontent.com.

## Smoothness (2026-12-05)
- The user found the 24 fps videos "lag lag" (choppy). The user chose **48 fps** for every video: set `"fps": 48` in plan.json
  (or STORY_FPS=48). Cost: ~80 s setup per segment + ~4.5 s per frame at 720x1280, so ~1.4x the 24 fps time.
  Frame interpolation (ffmpeg minterpolate) was tried and smears limbs and cuts: don't use it.
- Long renders: one background command may run at most 2 hours, so render in batches with `--segs`.
- Real speed at 48 fps, 720x1280, 4 samples, jobs 2: about 20 short segments (~37 s of video) per 2 hours. Plan batches of 10 segments.
