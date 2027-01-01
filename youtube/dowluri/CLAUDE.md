# DOWLURI — project brief (read this first)

## Owner
- Beginner in Blender. Give short, simple, step-by-step instructions.
- Little time: do as much as possible yourself.
- PC: Windows 11, i7-2600, 16 GB DDR3, NVIDIA GeForce GT 710 (2 GB). Too weak for Blender rendering: all rendering happens in the cloud session.
- Working folder: this one. Don't change files outside it without asking.

## Channel: DOWLURI
- Faceless long-form YouTube, 16:9, about 10 min, mainly US viewers.
- Series: "What If You Were Born As...". The viewer lives one life from birth to death, told in second person ("you").
- Earlier history videos got very few views. The owner disliked flat, slow scripts, the AI-picture look and basic code-drawn cartoons.
- ARCHIVEX already does "born as" history and myth lives without narration. Stand out with a strong narrator, viewer choices and an on-screen counter.

## Video 1: "What If You Were Born as Odysseus?"
- Why now: Nolan's *The Odyssey* made over $1.8B and returned to US theaters on Dec 11, 2026.
- Use Homer's story only. Never copy the film's costumes, shots, music or actors.
- Thumbnail text: "20 YEARS TO GET HOME"

Story beats:
1. Boyhood: a wild boar nearly kills you and leaves a scar.
2. You fake madness to avoid the war, and get caught.
3. The wooden horse and the fall of Troy.
4. The Cyclops cave (the BIG 3D scene).
5. Circe turns your men into pigs.
6. The Sirens.
7. You lose every ship and every man.
8. Calypso's island, then home after 20 years to suitors in your house, and the bow.

Devices:
- On-screen counter "CREW LEFT ALIVE" that falls until only you are left.
- A choice for the viewer every few minutes.
- Ending: what comes from Homer, what comes from later sources, and what historians can't prove.

Accuracy:
- Check facts before scripting.
- The fake-madness story is from later sources, not Homer's main story.
- Homer gives 12 ships but no exact crew total, so label any total as an estimate.

Next video ideas: Spartan, Mafia, Pharaoh, Ninja, billionaire's kid.

## Look
The reference is a dark 2D-style fantasy fight animation. Notes from the owner's 21-second reference clip:
- A simple round-headed character with thick black outlines and flat cartoon shading.
- Detailed painted-looking backgrounds: dark blue and teal forests and docks, with one glowing accent colour (electric blue).
- Fast action, then a sudden black-and-white impact frame with speed lines.
- Extreme close-ups of hands and weapons.
- A big fight followed by a funny cut (a calm bar scene).
- It doesn't need to match exactly; slightly lower quality is fine.
- Design an ORIGINAL main character. Don't copy the one in the reference.

## Build plan
- Blender with Eevee, toon shading and outlines. Avoid heavy Cycles scenes because of the 4 GB GPU.
- One rigged main character, reused at different ages.
- About 2 min full action, 5 min simple character scenes, 3 min maps and stills.
- The owner generates background images and short clips in Google Flow. Give full, ready-to-paste prompts.
- Render image sequences so a crash doesn't lose work. Join with ffmpeg.
- Save numbered versions. Never overwrite the only copy.
- Fast pace: a new visual every few seconds, subtle zooms and punch-ins, side callouts with arrows.

## Voice and script
- ElevenLabs voice: "Bateman - Deep and Seductive".
- The voiceover is plain paragraphs only: no notes, no break tags, clean wording.
- A very strong hook in the first seconds, light dark humour, no filler.
- The owner generates the audio and puts it in `audio/`. Time the video to it (use Whisper word timestamps, like EP01 in `../engine` and `../ep01-dentist`).
- For thumbnails, give a ready-to-paste image prompt.

## Folders
`script/`, `audio/`, `characters/`, `backgrounds/`, `scenes/`, `renders/`, `final/`

## Workflow gate
- Don't write the script or build the full video until the owner says "begin".
- After "begin": first make one 10-second test shot from the Cyclops cave, with Odysseus, a dark blue cave, one glowing light and one impact frame. Measure render time per frame, estimate the time for the full video, and show the test before doing anything else.

## Setup status (Dec 25, 2026)
- Folders created.
- The Blender, ffmpeg, GPU and Blender MCP checks are NOT done yet. They need a session that runs on the owner's Windows PC; a cloud session can't reach it.
- Official MCP is Blender Lab's add-on (needs Blender 5.1+), with setup at https://lab.blender.org/mcp-server/. Claude listing: https://claude.com/connectors/blender. Follow that page; don't use the community "MCP for Blender" or the PyPI `blender-mcp` package.
- The cloud session can run Blender 5.3.1 as the `bpy` pip package, using Mesa software rendering (no GPU).
  - Eevee with Freestyle at 1080p, 8 samples, on a simple scene: about 11 s per frame.
  - Workbench: about 1.4 s per frame.
  - Cycles CPU at 16 samples: about 22 s per frame.
  - Good for building scenes and test shots. Too slow for minutes of final action, so render those on the owner's GPU.
- DECISION (Dec 25): no Blender on the owner's PC. Use the "simple route": the owner makes Google Flow stills and the ElevenLabs voiceover, and the cloud session animates them (parallax, zooms, impact frames, counter, choices, captions, sound) with the engine in `../engine`.

## Video 2: "What If You Got $1 Every Time Someone Thought About You?" (Dec 29, 2026)
- Look: 3D cartoon in Blender, built from code in the cloud session. Broad style of the owner's "What If Your IQ Increased by 1 Every Second?" reference, with original characters, places and jokes. The owner called the 35 s coffee-shop sample "awesome".
- Script approved: `script/thought_dollar_v01.md`. Narrator text: `script/thought_dollar_FULL_voiceover.txt`.
- Narrator: ElevenLabs "Dmitry - Energetic and Confident" (replaces Bateman, which was too calm). File: `audio/thought_dollar_narrator_v01.mp3` (7:07, every word matches the script), word times in `audio/thought_dollar_narrator_v01_words.json`. The level is low (-22.5 LUFS), so raise it in the mix. The calm ending is read at about 200 words a minute: add pauses there.
- Other voices (YOU, MAYA, GREG, MOM): made here with the free Kokoro voices used in the sample.
- Code: `engine3d/toon3d.py`, `scenes/pilot3d/` (`cafe.py`, `art.py`, `finish.py`, `sound.py`). Final settings: 1920x1080, 2 samples, no GI, 4 workers, about 3.6-4.5 s per frame. Render every second frame first, then the rest.
- Mix: the voice sits about 18 dB above music and room sound. Keep that.
- Nothing may look default: every screen, poster, wallpaper and prop gets its own bold colours and artwork. Hands, phone grips, eyes and movement must look right.
- To do: 8 new places (office, night bedroom, party, street, park with goose, mansion, ice cream truck, bathroom), then render, mix, thumbnail, title and description.
- LIMIT: the owner has little weekly usage left until Friday, Jan 1. Work in few, large steps, reuse the cafe's characters and props, and send only milestone messages. Stop after the first two new places so the owner can check the usage meter.

### Full video build (Dec 29, 2026)
- Code in `scenes/ep02/`: `tl.json` (timeline), `shotlist.py`, `world.py` (places), `shots.py` (3D), `g2d.py` (drawn screens, captions, counter), `comp.py` (assembly), `snd.py` (mix), `thumb.py`. Length 8:43, 142 shots.
- Blender slowly leaks memory: the workers restart themselves above about 3.3 GB. Never run more than 4 at once.
- Output: `final/thought_dollar_FULL_v01.mp4` (every second frame), then a smoother v02. Publish kit: `final/publish_thought_dollar.md`.

- COLOUR RULE (Dec 29): the owner never wants teal, magenta, purple or beige/mustard "default" palettes again. Use vivid cobalt, tomato, tangerine, sky blue, leaf green, crimson, lemon. The approved cafe opening keeps its own colours.
- Use drawn 2D only for captions, counter and small pop-ups; everything else is real 3D. Send the owner only 1-2 messages per job.

### Status (Dec 29, 2026, 1:20 PM India)
- FINISHED: `final/thought_dollar_FINAL_v02.mp4` (8:43, 1080p, every second frame rendered). Sent to the owner. Publish kit: `final/publish_thought_dollar.md`.
- The owner wants thumbnails made separately, maybe in another AI. Ours: `final/thought_dollar_thumb_A_v3.jpg`, `_B_v3.jpg` (built by `scenes/ep02/thumb3d.py`).
- Owner's models for titles and thumbnails: the channels TOI and Miko (one clear scene, a real place behind it, huge emotion, 1-3 words, one word of the title in capitals). Never copy their characters.
- 3D layer over the scenes: `scenes/ep02/sprites.py` renders bubbles, coins and letters into `assets3d/`. Only captions and small screen text are flat.
- The smoother version (all frames) is NOT started: ask first.

### Glitch-free version (Dec 29-30, 2026)
- Owner's notes fixed: laptop on desk and lap, fitted pillow and quilt, clean narration cuts, new voice for Greg, no pop-ups on faces or text, 3D dog/pizza/Ohio/birds/coins.
- Character lines live in `audio/lines/` (read by `scenes/ep02/vline.py`). Output: `final/thought_dollar_FINAL_v04.mp4`.
- NO progress messages. Message the owner only with the finished video or when truly stuck. At 80% usage on Dec 29: stop at 85% and ask.

## Video 2 finished (Dec 30, 2026)
- Final file: `final/thought_dollar_FINAL_v06.mp4` (end card removed and "Make it a large" re-recorded at the user's request), upload text in `final/publish_thought_dollar.md`.
- Fixes after the user's glitch list: laptop under the typing hands, pillow and quilt fit, new manager voice lines, goose lunge as one movement, neighbor slides in, titles on enamel signs (`sign3` in hosts.py), hand skin tone per shot (`TONE`), captions clear of the phone hand.
- Next: the user wants an even more advanced video after a day's break. Wait for them to start it.

## Model channels, checked in vidIQ (Dec 30, 2026)
- TOI = `@TOI-Histoire` (French). Miko = `@mikoif` (English). Copy the pace, polish and story shape, never their characters, scripts or jokes.
- TOI posts about daily, 13 to 22 min, now about 20. Miko now mostly 15 to 30 min.
- Best ideas are hidden strength: "your grandma secretly trained you for 10 years" 45M, "choose your speed every morning" 27M, "mafia boss pretending to be a normal student" 15.7M, "everyone thinks you're weak" 14.5M, "1,000-pound weights for 10 years" 13.9M, "secretly trained in the Bermuda Triangle" 12.3M.
- TOI "earn $1 per step" (Dec 28) reached 7M in two days, the same family as our video 2.
- Thumbnails: one hero, one impossible object, a real place, 0 to 4 words or one number, often an arrow or label.
- Only their thumbnails and numbers were checked. Their actual footage has not been watched yet (vidIQ video watch costs 25 credits, needs the user's OK).
- vidIQ: the DOWLURI channel (`@dowluriofficial`, UCwR4qc5h3xKu-3si6DNdE1g) is on the second vidIQ connector (label "abhi yt", 170 credits on Dec 30, refills Jan 6). The first connector only has the finance channel. Reports cost 5 credits each.
- When the user says "start" (about Jan 1): check video 2 first (views, retention, traffic sources), ask before the 25-credit video watch, then plan video 3 on the secret-strength idea with an original hero and script.

## TOI video studied (Jan 1, 2027): first 65 s of "in this city drinking is illegal", phone recording
One frame per second plus every cut was viewed, and the narration was transcribed.
- Pace: about 37 cuts in 65 s (one per 1.7 s). About 206 words, 190 a minute, almost no silence.
- No captions, counters, pop-ups or floating text at all. Words appear only on real things (signs, phone).
- Look: 3D sets and bodies, flat two-tone shading, even dark navy outline, face DRAWN on a plain round head (big dark eyes, brows, small mouth). Soft pale sunny sets, long shadows, blurred far background; the hero is the only strongly saturated thing.
- Every sentence has its own literal picture (coin, lips, feet, phone, last leaf falling, spoon reflection). Shot sizes change constantly: wide, face, hand, object, own-eyes view.
- Story: rule in the first 4 s, three quick rule jokes, body feels it, wish at the fountain, warm home, then danger (a parent at the table seems to wear a police badge).
- Video 2 differs: dark busy patterned rooms, captions and counters all the time, shiny skin and detailed eyes. Next video: lighter, simpler, cleaner.
- Idea proposed: "What If You Got STRONGER Every Time Someone LAUGHED at You?" Waiting for the user's yes before the 30 s sample.

## To study later: KITO (@KITO-Histoire), sent by the user on 1 Jan 2027
- 5 videos in 7 days, 21.7k subscribers: secret grandpa training 2.8M, alarm clock speed 1M, buy with your lifetime 667k, everyone thought you were weak 520k, became the boss 283k (20 h old). Length 18 to 26 min.
- Titles: "What If You..." + one very specific impossible situation, key words in ALL CAPS. Thumbnails: one clear picture, 0 to 5 words, often one number (1000 KG, -50 YEARS).
- EP03 title already fits this: "What If You Got STRONGER Every Time Someone LAUGHED at You?" Do not copy their white-head, red-hoodie character.

## EP03 "stronger when laughed at": sample v04 approved (1 Jan 2027)
- Look, colours, bus and sound mix of `final/stronger_sample_v04.mp4` are approved. Change asked: the opening felt sudden. No rescue scene at the start; tell the story in order, each event causing the next. The bridge rescue comes late, with a proper build-up.
- Full script: `script/stronger_FULL_voiceover_v02.txt` (under 8,496 characters, the user's ElevenLabs credits, one narrator reads everything). Waiting for the user's ElevenLabs recording, then build the full video. Keep improving light, zooms, effects and detail in every scene.
- KITO "control the WORLD with your HAND" (first 34 s, every half second viewed, narration transcribed): about 1.2 s per shot, 15 short lines. One place for a long stretch, seen from many angles (wide, back of head, face, hand, object, top view). Calm start: one small action, then a surprise. Face changes in nearly every shot (smug, shocked, star eyes, sweat drop). Side gags for one line (printer shop) in a completely different colour set. Glowing edge lights, dust motes, drifting clouds and small moving things everywhere, so no frame is still. No captions.
- Voice mix rule: music at least 12 dB and effects 20 dB under speech, loud hits only between lines, no sirens under talking.
