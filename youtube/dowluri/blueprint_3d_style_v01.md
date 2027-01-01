# DOWLURI: 3D style blueprint v01 (awaiting approval)

Reference: "What If Your IQ Increased by 1 Every Second?" (NibosVerse, 164k views in 9 days).
Source: 36-second phone screen recording, player area 592x330. Everything below is measured from that clip only.
Limits: the opening seconds of the original may be missing, and audio was analysed by measurement and transcription, not by ear.

## 1. Reference analysis

### Visual identity
- Real 3D scenes with cartoon shading. Not 2D, not illustrated stills.
- Characters: ball heads, tube limbs, simple hands. Thin black outline on characters; props mostly have none, so characters pop.
- Faces are flat 2D drawings on the 3D head: big eyes, thick brows, small mouth. Cheap to animate, very expressive.
- Every supporting character is one base body with a different hair, colour and prop.
- One warm sun through window blinds. Its striped shadows fall across walls, floor and heads. This does most of the "expensive" work.
- Saturated props (red, teal, purple, blue) against neutral walls. The front of the room is plain teal, so the teacher reads instantly.
- Lived-in set: books, bins, posters, written whiteboard, clock with the school's name, backpacks, autumn trees outside.
- Dust floating in the light; soft pink glow on faces.

### Camera and depth
- Almost every shot has three layers: a big dark shoulder or head in front, the subject, then a busy background.
- The camera is locked or drifts very slowly. The teacher shot has zero measurable drift. Characters create the movement.

### Animation
- Something moves in about 97% of frames.
- Long quiet hold, then a fast change: at about 3.8 s the hero goes from half-asleep to wide-eyed in roughly a quarter of a second.
- Head turns and tilts carry the acting. Hands gesture on stressed words. Blinks.
- Background students keep writing, glancing and shifting. Nobody is frozen.

### Editing
- 10 shots in 36 s, from 1.3 s to 6.3 s long. This is not fast cutting. Performance holds attention.
- Order: hero close-up, friend, over-shoulder, teacher, test-paper insert, hero, clock insert, extreme close-up, medium, wide reveal.
- The whole room is shown only at 35 s, after the premise lands.

### Story
- 0-22 s: ordinary, relatable, funny problem. 23 s: the rule. 24 s: the counter appears.
- The IQ counter starts huge in the centre, then docks top-right at about 33 s and stays.
- Second person ("you"), dry jokes, characters also speak their own lines.
- About 160 words per minute. Captions: 1-3 words, white, black outline.

### Sound
- Speech about -18.5 dB; bed in the pauses about -30 to -35 dB.
- Loud effects land in pauses just before cuts (about 5.6, 14.7 and 19.3 s).
- The deepest silence in the clip (-43 dB, 22.2-22.7 s) comes right before the premise.

## 2. Why our Odysseus video looked flat
1. It was still pictures with zooms and pans. Nobody acted.
2. No real light or depth: one flat plate per shot.
3. The hero was regenerated for each image, so he changed (including the two-headed shot).
4. Sets changed every shot, so there was no sense of place.
5. Effects (flashes, whooshes, shake) stood in for performance.

## 3. What we adapt, and what we don't copy
Adapt: 3D toon look, 2D faces, sun-stripe lighting, three-layer framing, hold-then-snap acting, counter device, silence before the premise, late wide reveal.
Do not copy: Nibo's design (white ball head, black stick body), the IQ premise, the classroom scene, the script or its jokes.

Original hero (proposal): slightly egg-shaped head in warm clay orange, one messy hair tuft, mustard hoodie, teal sneakers, tired eyelids as the default look.

## 4. Production pipeline
1. Script with a picture for every line. Owner approves.
2. Storyboard, shot by shot, with every field from the directive.
3. Character sheet: hero plus 5-6 supporting characters from one rig. Owner approves.
4. Sets built once in Blender and reused, so locations never change by accident.
5. Voiceover from the owner (ElevenLabs): narrator plus 2-3 character voices.
6. Animation timed to the words: pose library, 2D face library, mouth shapes from the audio, blinks, background idles.
7. Render as image sequences in resumable parts.
8. Edit: captions, counter, colour, sound effects, music that changes per section, planned silences.
9. Quality check against the reference, shot by shot, then export 1920x1080, 30 fps, H.264, AAC.

Mistakes to avoid: same camera move twice in a row, frozen extras, empty walls, effects instead of acting, wall-to-wall music.

## 5. Tools
Available and tested: Blender 5.3.1, FFmpeg, Python, Whisper word timing, local still-image model, Mixkit music and effects.
Not available: GPU, After Effects, any video-generation model, ElevenLabs access (owner supplies the audio).

Speed test on this machine (grey-box room, 16 dummy characters, outlines, sun shadows, Eevee):
| Setting | Seconds per frame |
|---|---|
| 1280x720, 8 samples | 8.0 |
| 1920x1080, 8 samples | 11.3 |
| 1920x1080, 16 samples | 20.7 |

- 30-second pilot (900 frames) at 1080p, 8 samples: about 3 hours. Real sets may be slower.
- 8-minute video (14,400 frames): about 45 hours. Not practical here; needs a rented or free GPU.

Technical note: set MESA_SHADER_CACHE_DIR to a fresh folder in each new container. A cache from a different CPU crashes Blender (exit code 132).

## 6. Gates
1. Owner approves this blueprint and picks the topic.
2. 30-second pilot, rendered here, no cost.
3. Only if the pilot is approved: choose a GPU, then build the full video.
