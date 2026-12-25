"""Generate Odysseus shot images locally with SDXL-Turbo (CPU, bf16).
genv/bin/python gen_odysseus.py OUTDIR [ids...]  -> OUTDIR/<id>_<seed>.png"""
import sys, os, torch
from diffusers import AutoPipelineForText2Image
torch.set_num_threads(4)
STYLE = "cartoon illustration, graphic novel style, bold black outlines, cel shaded, dramatic cinematic lighting, highly detailed painted background, "
HERO = "a Greek warrior with a short black beard, bronze helmet with red crest, red tunic and red cape"
P = {
 "ithaca": "a small rocky Greek island at sunrise, ancient stone houses with flat roofs, olive trees, goats, turquoise sea, golden light, wide shot",
 "boar": "a teenage boy with a spear in a dark pine forest, a huge angry wild boar with long white tusks charging at him, action",
 "scar": "close-up of a man's knee with a long white scar, warm firelight, dark background",
 "family": "a bearded Greek king and his wife with long dark hair holding a baby, sunny ancient Greek palace courtyard with columns, happy",
 "messenger": "a messenger kneeling in a dark ancient Greek throne hall holding up a scroll, a bearded king on a throne frowning, torches",
 "plough": "a crazy bearded man with wild eyes pushing a wooden plough pulled by an ox, throwing white salt on a field, funny",
 "baby": "a baby lying on the ground in a ploughed field in front of a wooden plough, low angle, dramatic",
 "troywalls": "huge ancient stone city walls on a hill, thousands of soldiers and tents on the beach, many ships on the sand, smoke, sunset, epic wide shot",
 "horse": "a giant wooden horse statue made of planks on wheels in front of huge city gates at sunset, crowds pulling it with ropes",
 "horsenight": "night, soldiers climbing down a rope from a hatch in the belly of a giant wooden horse statue, torches, moonlight",
 "troyburn": "an ancient walled city burning at night, huge flames and smoke, orange sky, epic",
 "party": "sailors partying on a beach at night around a big campfire, drinking from clay jars, ships in the background, funny",
 "attack": "dawn, an army with spears charging down a hill toward panicking sailors running to their ships on a beach",
 "lotus": "sailors lying happily asleep in a field of glowing pink flowers on a tropical island, dreamy magical light",
 "caveentry": "a group of ancient Greek sailors walking into an enormous cave in a cliff, giant wheels of cheese and lambs inside",
 "cyclops": "inside a dark cave, a huge one-eyed cyclops giant rolling a giant boulder across the bright cave entrance, tiny men in the foreground",
 "wine": "a huge one-eyed cyclops giant sitting by a fire in a cave drinking from a giant wooden bowl of red wine, a small warrior holding it up",
 "stake": "inside a dark cave, men carrying a long wooden stake with a glowing red-hot tip, sneaking toward a huge sleeping giant, embers",
 "sheep": "giant woolly rams walking out of a cave at dawn, men hiding under their bellies, a huge blind giant feeling their backs",
 "boulder": "a furious cyclops giant on a cliff throwing a huge boulder at a small ancient ship at sea, giant splash",
 "poseidon": "Poseidon the bearded sea god rising huge out of a stormy ocean holding a trident, glowing eyes, lightning, giant waves",
 "aeolus": "an old king with wild white hair on a floating island in the clouds handing a leather bag tied with silver cord to a sailor, swirling wind",
 "nightisle": "night at sea, an ancient ship near a dark island with small orange fires on the shore, stars",
 "windbag": "sailors opening a leather bag, a gigantic storm bursting out of it, swirling winds and lightning, ship tilting",
 "giants": "a narrow harbor surrounded by tall cliffs, giants on top throwing boulders down onto ancient ships, ships breaking apart",
 "circe": "a beautiful enchantress with long black hair and a golden dress holding a glowing golden cup in a marble palace in a forest, pigs at her feet",
 "pigs": "several pigs in a stone pen looking sad, a magical purple glow, funny",
 "hermes": "the god Hermes with winged sandals and a winged helmet handing a glowing white flower to a warrior on a forest path",
 "underworld": "a misty grey shore at the edge of the world, pale glowing ghosts rising out of fog, an old blind prophet with a staff, eerie",
 "mother": "a warrior reaching out to hug a translucent glowing ghost of an old woman, his arms passing through her like smoke, foggy, sad",
 "sirens": "a man tied to the mast of an ancient ship, sailors rowing, mysterious beautiful women singing on sharp rocks with shipwrecks, teal sea",
 "scylla": "a monstrous six-headed sea serpent reaching down from a cliff toward a small ancient ship, a giant whirlpool on the other side",
 "cattle": "golden glowing cattle in a sunny island meadow, hungry sailors hiding behind rocks staring at them, bright sun",
 "thunder": "a giant lightning bolt from black storm clouds striking an ancient ship and breaking it apart in a raging sea, epic",
 "calypso": "a lonely man sitting on a beach at sunset looking at the sea, a beautiful nymph watching from a cave covered in vines and flowers",
 "raft": "a man clinging to a small broken raft on a gigantic storm wave, lightning, epic",
 "beggar": "a hunched old beggar with grey hair, rags and a walking stick walking toward an ancient Greek palace on a hill at dusk",
 "argos": "a very old thin dog lying on straw by a palace gate lifting its head toward an old beggar, warm sad light",
 "nurse": "an old woman washing the feet of an old beggar in a bronze bowl by firelight, shocked expression",
 "suitors": "a huge ancient Greek feast hall full of rude young men feasting and drinking wine, throwing bones, laughing",
 "bow": "an old beggar in rags stringing a huge curved bow in a feast hall while shocked young men stare",
 "axes": "an arrow flying in a straight line through the rings of twelve bronze axe heads in a row, motion blur",
 "hallfight": "a warrior standing in a doorway aiming a great bow, men panicking and flipping tables in a feast hall, dramatic, no blood",
 "reunion": "a bearded man and a woman with long dark hair hugging in a candlelit bedroom, emotional",
 "ruins": "ancient stone ruins on a grassy hill under a blue sky, crumbling walls, archaeologists",
 "hero_ship": HERO + " standing on the deck of an ancient ship at sunset, looking at the horizon, determined",
 "hero_cave": HERO + " holding a spear in a dark blue cave lit by orange firelight, scared, looking up",
 "hero_mast": HERO + " tied to the mast of a ship with ropes, screaming, stormy teal sea",
 "hero_alone": HERO + " floating alone on wreckage in a dark sea at night, lightning in the distance",
 "map": "an old parchment map of the ancient Mediterranean sea, islands, sea monsters drawn in the corners, top-down",
}
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ids = sys.argv[2:] or list(P)
pipe = AutoPipelineForText2Image.from_pretrained("stabilityai/sdxl-turbo", dtype=torch.bfloat16, variant="fp16")
pipe.set_progress_bar_config(disable=True)
for k in ids:
    for seed in (1, 2, 3):
        f = f"{out}/{k}_{seed}.png"
        if os.path.exists(f): continue
        g = torch.Generator().manual_seed(seed * 1000 + len(k))
        pipe(STYLE + P[k], num_inference_steps=4, guidance_scale=0.0, width=1024, height=576, generator=g).images[0].save(f)
        print(f, flush=True)
