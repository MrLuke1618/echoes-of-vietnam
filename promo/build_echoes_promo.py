"""
Builds BOTH Promo Videos for Game #002 (Echoes of Vietnam):
  1. Echoes_of_Vietnam_Stickman_Devlog.mp4 (~2.5 min Hybrid Nón Lá Stickman + Raw Gameplay)
  2. 002_echoes-of-vietnam_Stickman_Promo.mp4 (~75s Fast-Paced YouTube/Shorts Hybrid Promo)

Features:
  - Uses E:\\Playground Games Projects\\Echoes Of Vietnam Raw Gameplay All Features Included.mp4 (1080p60)
  - Interleaved Nón Lá & Lotus-Lantern Stickman Presenter + Curated Gameplay Highlights
  - Dedicated 100% in-game Music Box & Chime audio showcase windows (smart volume ducking during VO)
  - OpenCV text-density scan on gameplay frames to place subtitles without overlapping HUD/UI
  - Strict 1-line white ASS subtitles with thin black outline and yellow active-word pop
  - Clear community message: Game #2 in the Challenge series, more games coming soon,
    playtest & share ideas for genre-mixing games (by gamers, for gamers), and Dec 6, 2026 submission vote.
"""
import argparse
import os
import re
import subprocess
import sys
import time

sys.path.insert(0, r"E:\Playground Games Projects\_templates")
from stickman_devlog_intro import render_clip
from edit_devlog import scan_gameplay_safe_margin_v, write_bouncing_ass


SRC_GAME = r"E:\Playground Games Projects\Echoes Of Vietnam Raw Gameplay All Features Included.mp4"
PROMO_DIR = r"E:\Playground Games Projects\games\002-echoes-of-vietnam\promo"
ACESTEP_BGM = os.path.join(PROMO_DIR, "echoes_of_vietnam_acestep_bgm.wav")
ACESTEP_BGM_MP3 = os.path.join(PROMO_DIR, "echoes_of_vietnam_acestep_bgm.mp3")
LOCKED_VOICE = "en-US-AndrewMultilingualNeural"
STICKMAN_THEME = "lotus_adventurer"


def probe_duration(path: str) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", path,
    ]).decode().strip()
    return float(out)


def make_vo(text: str, out_mp3: str) -> float:
    if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
        return probe_duration(out_mp3)
    for attempt in range(1, 6):
        try:
            time.sleep(1.0)
            subprocess.run([
                "edge-tts", "--voice", LOCKED_VOICE,
                "--rate=+4%", "--pitch=-2Hz", "--text", text, "--write-media", out_mp3,
            ], check=True)
            if os.path.exists(out_mp3) and os.path.getsize(out_mp3) > 0:
                return probe_duration(out_mp3)
        except subprocess.CalledProcessError:
            if attempt == 5:
                raise
            time.sleep(2.5 * attempt)
    return probe_duration(out_mp3)


def build_video(
    acts: list,
    work_dir: str,
    out_video: str,
    w_model,
    safe_margin_v: int,
    gameplay_sub_y: int,
    stickman_sub_y: int,
) -> None:
    os.makedirs(work_dir, exist_ok=True)
    os.makedirs(os.path.dirname(out_video), exist_ok=True)

    timeline_cursor = 0.0
    video_segments = []  # (path, start, end, is_stickman)
    stick_intervals = [] # (start_sec, end_sec) for Stickman presenter cards
    vo_events = []       # (vo_path, offset_sec, dur_sec)
    all_words = []       # {"word", "start", "end", "y_pos"}

    for act in acts:
        vo_path = os.path.join(work_dir, f"{act['id']}_vo.mp3")
        vo_dur = make_vo(act["vo"], vo_path)
        w_res = w_model.transcribe(
            vo_path,
            fp16=False,
            word_timestamps=True,
            language="en",
            temperature=0.0,
        )

        token_fixes = {
            "twinkwong": "Tuyen",
            "tuyenquang": "Tuyen",
            "chow": "Cao",
            "coil": "Koi",
            "coil,": "Koi,",
            "-free": "Free",
            "played": "playtest",
            "us": "",
            "maker's": "Makers",
        }
        act_words = []
        for seg in w_res.get("segments", []):
            for w in seg.get("words", []):
                wt = re.sub(r"[^A-Za-z0-9'.!?,-]", "", w["word"])
                if not wt:
                    continue
                low = wt.lower()
                if low in token_fixes:
                    wt = token_fixes[low]
                # Collapse hyphenated tokens like "HUD" + "-free" into clean spacing
                if wt.startswith("-") and len(wt) > 1:
                    wt = wt[1:]
                if not wt:
                    continue
                act_words.append({"word": wt, "start": float(w["start"]), "end": float(w["end"])})

        for w_i in range(1, len(act_words) - 1):
            if (
                act_words[w_i - 1]["word"].lower() == "click"
                and act_words[w_i]["word"].lower() == "the"
                and act_words[w_i + 1]["word"].lower() == "play"
            ):
                act_words[w_i]["word"] = "to"

        if act["type"] == "stickman":
            seg_dur = round(vo_dur + 0.85, 2)
            clip_path = os.path.join(work_dir, f"{act['id']}.mp4")
            render_clip(
                clip_path,
                seg_dur,
                act["headline"],
                act["subline"],
                act["badge"],
                act["mode"],
                theme_name=STICKMAN_THEME,
            )
            video_segments.append((clip_path, 0.0, seg_dur, True))
            stick_intervals.append((timeline_cursor, timeline_cursor + seg_dur))

            vo_offset = timeline_cursor + 0.25
            vo_events.append((vo_path, vo_offset, vo_dur))
            for aw in act_words:
                all_words.append({
                    "word": aw["word"],
                    "start": vo_offset + aw["start"],
                    "end": vo_offset + aw["end"],
                    "y_pos": stickman_sub_y,
                })
            timeline_cursor += seg_dur
        else:
            seg_dur = sum(e - s for s, e in act["clips"])
            for cs, ce in act["clips"]:
                video_segments.append((SRC_GAME, cs, ce, False))

            if act.get("vo_at_end"):
                vo_offset = timeline_cursor + max(0.4, seg_dur - vo_dur - 0.5)
            else:
                vo_offset = timeline_cursor + 0.35

            vo_events.append((vo_path, vo_offset, vo_dur))
            for aw in act_words:
                all_words.append({
                    "word": aw["word"],
                    "start": vo_offset + aw["start"],
                    "end": vo_offset + aw["end"],
                    "y_pos": gameplay_sub_y,
                })
            timeline_cursor += seg_dur

    print(f"Timeline [{os.path.basename(out_video)}]: {timeline_cursor:.2f}s ({timeline_cursor/60:.2f}m), {len(all_words)} words.")

    word_y_lookup = [(w["start"], w["y_pos"]) for w in all_words]

    def pos_for_time(t: float) -> int:
        best_y = gameplay_sub_y
        best_d = 1e9
        for wt, wy in word_y_lookup:
            d = abs(wt - t)
            if d < best_d:
                best_d = d
                best_y = wy
        return best_y

    ass_path = os.path.join(work_dir, "bouncing_subs_scanned.ass")
    write_bouncing_ass(all_words, ass_path, default_margin_v=safe_margin_v, pos_override_fn=pos_for_time)

    file_indices = {}
    ffmpeg_inputs = []

    def get_idx(path: str) -> int:
        if path not in file_indices:
            file_indices[path] = len(file_indices)
            ffmpeg_inputs.extend(["-i", path])
        return file_indices[path]

    for seg_path, _, _, _ in video_segments:
        get_idx(seg_path)
    for vo_path, _, _ in vo_events:
        get_idx(vo_path)

    bgm_path = ACESTEP_BGM if os.path.exists(ACESTEP_BGM) else ACESTEP_BGM_MP3
    bgm_idx = None
    if os.path.exists(bgm_path):
        bgm_idx = len(file_indices)
        ffmpeg_inputs.extend(["-stream_loop", "-1", "-i", bgm_path])

    fc = []
    concat_refs = []
    for i, (seg_path, s, e, is_stick) in enumerate(video_segments):
        idx = file_indices[seg_path]
        if is_stick:
            fc.append(f"[{idx}:v]setpts=PTS-STARTPTS[sv{i}];")
            fc.append(f"[{idx}:a]aresample=44100,aformat=channel_layouts=stereo,asetpts=PTS-STARTPTS[sa{i}];")
        else:
            fc.append(f"[{idx}:v]trim=start={s:.2f}:end={e:.2f},setpts=PTS-STARTPTS[sv{i}];")
            fc.append(f"[{idx}:a]atrim=start={s:.2f}:end={e:.2f},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=stereo[sa{i}];")
        concat_refs.append(f"[sv{i}][sa{i}]")

    n_segs = len(video_segments)
    abs_ass = os.path.abspath(ass_path).replace("\\", "/")
    if len(abs_ass) >= 2 and abs_ass[1] == ":":
        abs_ass = abs_ass[0] + "\\:" + abs_ass[2:]

    fc.append(f"{''.join(concat_refs)}concat=n={n_segs}:v=1:a=1[vcat][acat];")
    fc.append(f"[vcat]subtitles='{abs_ass}'[vout];")

    duck_conds = "+".join([f"between(t,{vs:.2f},{vs + vd:.2f})" for _, vs, vd in vo_events])
    fc.append(f"[acat]volume='if(gt({duck_conds},0),0.18,1.0)':eval=frame[bg];")

    mix_refs = ["[bg]"]
    if bgm_idx is not None:
        stick_conds = "+".join([f"between(t,{ss:.2f},{se:.2f})" for ss, se in stick_intervals]) or "0"
        fade_st = max(0.0, timeline_cursor - 1.2)
        fc.append(
            f"[{bgm_idx}:a]atrim=0:{timeline_cursor:.2f},asetpts=PTS-STARTPTS,"
            f"aresample=44100,aformat=channel_layouts=stereo,"
            f"volume='if(gt({stick_conds},0),0.26,0.14)':eval=frame,"
            f"afade=t=in:st=0:d=0.6,afade=t=out:st={fade_st:.2f}:d=1.2[acestep_bgm];"
        )
        mix_refs.append("[acestep_bgm]")
    for j, (vo_path, vs, _) in enumerate(vo_events):
        v_idx = file_indices[vo_path]
        delay_ms = int(round(vs * 1000))
        fc.append(f"[{v_idx}:a]aresample=44100,aformat=channel_layouts=stereo,adelay={delay_ms}|{delay_ms},volume=1.08[vo{j}];")
        mix_refs.append(f"[vo{j}]")

    fc.append(f"{''.join(mix_refs)}amix=inputs={len(mix_refs)}:duration=first:normalize=0[aout]")

    subprocess.run([
        "ffmpeg", "-y",
        *ffmpeg_inputs,
        "-filter_complex", "".join(fc),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-ar", "44100", "-b:a", "192k", "-movflags", "+faststart",
        out_video,
    ], check=True)
    print(f"DONE: {out_video}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--which", choices=["all", "devlog", "promo"], default="all")
    args = parser.parse_args()

    safe_margin_v = scan_gameplay_safe_margin_v(SRC_GAME, sample_times=[115.0, 175.0, 325.0, 445.0])
    gameplay_sub_y = 1080 - safe_margin_v
    stickman_sub_y = 1012

    import whisper
    w_model = whisper.load_model("base")

    if args.which in ("all", "devlog"):
        devlog_acts = [
            {
                "type": "stickman",
                "id": "d_act1_intro",
                "mode": "intro",
                "badge": "GAME #2 | $100K CHALLENGE",
                "headline": "ECHOES OF VIETNAM",
                "subline": "2nd Game Built for Contest|More Genre-Mixing Games Coming Soon|Designed by Gamers, for Gamers",
                "vo": (
                    "Check out Echoes of Vietnam on Google Playground! This is the second game I am building "
                    "for the Playground Game Makers Challenge, and more games are coming soon during the contest."
                ),
            },
            {
                "type": "gameplay",
                "id": "d_act2_world_outfits",
                "clips": [(4.0, 15.0), (49.0, 62.0), (77.0, 90.0)],  # 37s
                "vo": (
                    "Explore all thirty-four Vietnamese provinces North to South, unlock twelve hero outfits "
                    "with Sacred Halos and Celestial Spirit Wings, and master thirty-four custom mini-games."
                ),
                "vo_at_end": False,
            },
            {
                "type": "gameplay",
                "id": "d_act3_minigames",
                "clips": [(110.0, 124.0), (136.0, 148.0), (168.0, 183.0)],  # 41s
                "vo": (
                    "From silk-ribbon weaving in Tuyen Quang to Cao Bang water-wheels and Spirit Shrines, "
                    "every province has a unique interactive challenge. Listen to the chime and gentle score."
                ),
                "vo_at_end": False,
            },
            {
                "type": "stickman",
                "id": "d_act4_ideas",
                "mode": "intro",
                "badge": "BY GAMERS, FOR GAMERS",
                "headline": "PLAYTEST & SHARE IDEAS",
                "subline": "Tell Me What Genres to Mix Next|15-Song Music Box & 22 Languages|HUD-Free 1280x720 Photo Mode",
                "vo": (
                    "Please playtest the game right now and drop your ideas in the comments, so I can build "
                    "even more awesome genre-mixing games designed by gamers, for gamers."
                ),
            },
            {
                "type": "gameplay",
                "id": "d_act5_music_photo",
                "clips": [(252.0, 266.0), (322.0, 336.0), (438.0, 452.0), (466.0, 478.0)],  # 54s
                "vo": (
                    "Discover emerald lotus ponds with golden koi, twenty-two languages, fifteen regional "
                    "Vietnamese songs with live traditional synthesis, and HUD-free JPEG Photo Mode."
                ),
                "vo_at_end": False,
            },
            {
                "type": "stickman",
                "id": "d_act6_outro",
                "mode": "outro",
                "badge": "DEADLINE: DECEMBER 6, 2026",
                "headline": "VOTE WHICH GAME I SUBMIT!",
                "subline": "Final Submission Ends December 6, 2026|Comment Which Game Should Compete|Play: https://playground.google/g/GcJTxO",
                "vo": (
                    "Final submission ends on December sixth, twenty twenty-six, and I want to hear from you "
                    "which game created by me should be submitted for a chance at the prize! Click to play Echoes "
                    "of Vietnam on Google Playground using the link in the pinned comment and description."
                ),
            },
        ]
        build_video(
            devlog_acts,
            os.path.join(PROMO_DIR, "work_devlog"),
            os.path.join(PROMO_DIR, "Echoes_of_Vietnam_Stickman_Devlog.mp4"),
            w_model,
            safe_margin_v,
            gameplay_sub_y,
            stickman_sub_y,
        )

    if args.which in ("all", "promo"):
        promo_acts = [
            {
                "type": "stickman",
                "id": "p_act1_hook",
                "mode": "intro",
                "badge": "GAME #2 | $100K CHALLENGE",
                "headline": "ECHOES OF VIETNAM",
                "subline": "2nd Game Built for Contest|More Genre-Mixing Games Coming Soon|Designed by Gamers, for Gamers",
                "vo": (
                    "Check out Echoes of Vietnam on Google Playground, the second game I am building for the "
                    "challenge contest, with more genre-mixing games coming soon!"
                ),
            },
            {
                "type": "gameplay",
                "id": "p_act2_highlights",
                "clips": [(49.0, 58.0), (78.0, 87.0), (137.0, 146.0)],  # 27s
                "vo": (
                    "Explore all thirty-four Vietnamese provinces with thirty-four unique mini-games, "
                    "twelve evolving winged outfits, fifty achievements, and a fifteen-song cultural Music Box."
                ),
                "vo_at_end": False,
            },
            {
                "type": "gameplay",
                "id": "p_act3_photo_music",
                "clips": [(169.0, 179.0), (324.0, 333.0), (467.0, 476.0)],  # 28s
                "vo": (
                    "Playtest today and share your ideas so we can craft more games by gamers, for gamers!"
                ),
                "vo_at_end": True,
            },
            {
                "type": "stickman",
                "id": "p_act4_cta",
                "mode": "outro",
                "badge": "DEADLINE: DECEMBER 6, 2026",
                "headline": "WHICH GAME SHOULD I SUBMIT?",
                "subline": "Final Submission Ends December 6, 2026|Vote in Comments for the Prize Entry|Play: https://playground.google/g/GcJTxO",
                "vo": (
                    "Final submission ends December sixth, twenty twenty-six! Tell me which of my games to submit "
                    "for the prize, and click to play Echoes of Vietnam in the pinned comment right now!"
                ),
            },
        ]
        build_video(
            promo_acts,
            os.path.join(PROMO_DIR, "work_1min"),
            os.path.join(PROMO_DIR, "002_echoes-of-vietnam_Stickman_Promo.mp4"),
            w_model,
            safe_margin_v,
            gameplay_sub_y,
            stickman_sub_y,
        )


if __name__ == "__main__":
    main()
