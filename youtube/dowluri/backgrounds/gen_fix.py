"""Second pass for shots with anachronisms / missing subjects. Saves seeds 4-7."""
import sys, os, torch
from diffusers import AutoPipelineForText2Image
torch.set_num_threads(4)
STYLE = "ancient Greek myth, bronze age, cartoon illustration, graphic novel style, bold black outlines, cel shaded, dramatic cinematic lighting, detailed painted background, "
G = "small ancient Greek galley with one square sail and oars"
P = {
 "horse": "a huge wooden horse statue built from wooden planks on a wooden platform with wheels, in front of massive stone city gates of a bronze age city, crowd in tunics pulling ropes, sunset",
 "horsenight": "night, a huge wooden horse statue made of planks, a trapdoor open in its belly, soldiers in bronze helmets climbing down a rope ladder, moonlight, torches",
 "troyburn": "a bronze age citadel with thick stone walls and flat-roofed mudbrick houses burning at night, huge flames and smoke",
 "suitors": "a stone feast hall with columns, rowdy young men in tunics eating roast meat and drinking from bronze cups and clay jugs, torches",
 "reunion": "a stone bedroom lit by oil lamps, a bearded man in a tunic hugging a woman with long dark braided hair in a Greek dress, emotional",
 "party": "sailors in tunics partying on a beach at night around a bonfire, drinking from clay amphorae, " + G + " pulled up on the sand",
 "plough": "a bearded man in a tunic with crazy wild eyes guiding a simple wooden plough pulled by an ox, throwing white salt, soldiers in bronze helmets watching, funny",
 "baby": "a baby wrapped in white cloth lying in the dirt of a ploughed field, a simple wooden plough pulled by an ox stopping just in front of the baby, low angle",
 "axes": "twelve bronze axes standing upright in a straight row on a stone floor, an arrow flying through the holes in the axe heads",
 "giants": "enormous giant men standing on top of tall sea cliffs throwing boulders down onto ships in a narrow harbor, ships breaking, splashes",
 "nightisle": "night at sea, a " + G + ", a dark island ahead with tiny orange campfires on the shore, starry sky",
 "thunder": "a giant lightning bolt striking a " + G + " and breaking it apart in a stormy sea",
 "messenger": "a dusty messenger in a tunic kneeling before one bearded king on a throne in a stone hall, holding out a scroll, torches",
 "boulder": "a giant one-eyed cyclops standing on a seaside cliff throwing a huge rock at a " + G + " rowing away, huge splash",
}
out = sys.argv[1]
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", dtype=torch.bfloat16, variant="fp16")
pipe.set_progress_bar_config(disable=True)
for k in (sys.argv[2:] or list(P)):
    for seed in (4, 5):
        f = f"{out}/{k}_{seed}.png"
        if os.path.exists(f): continue
        g = torch.Generator().manual_seed(seed * 777 + len(k))
        pipe(STYLE + P[k], num_inference_steps=4, guidance_scale=0.0, width=1024, height=576, generator=g).images[0].save(f)
        print(f, flush=True)
