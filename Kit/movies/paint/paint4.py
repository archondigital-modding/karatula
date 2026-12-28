import subprocess,json,os
ST="""A hand-painted 1980s Filipino movie poster painting by a commercial sign artist, on canvas. The painting is cropped in tight and fills the whole image edge to edge: no wooden frame, no stretcher bars, no nails, no wall, no border.

Style: old Filipino movie-ad caricature. Oversized heads with realistically painted, expressive faces on smaller bodies, exaggerated features, confident draftsmanship. Realistic human eyes with eyelids. NOT a flat cartoon, NOT round googly eyes, not digital, not airbrushed, not 3D. Thick enamel paint with visible flat-brush strokes, ochre and orange skin, deep brown hard-edged shadows, thin cool highlights in black hair, saturated colours, thin dark contour lines, looser brushwork in clothes and background.

All people are clearly adults, invented, and must not resemble any real actor, celebrity or existing film character. Fully dressed.

"""
EN="\n\nNo text, letters, numbers, logos, signs, watermarks or signatures anywhere."
S={
'ligaya':"""Scene: 1990s campus romantic comedy at golden sunset. In the exact centre a couple in their early twenties sits on a wooden park bench facing us. He is lanky and lovestruck, floppy 1990s centre-parted hair, blue plaid shirt over a white T-shirt, nervously strumming an acoustic guitar and singing with eyebrows raised, a bead of sweat. She has long black hair and a red headband, cream blouse, hugging a thick stack of thesis papers, looking sideways at him with an amused, charmed smile. Loose pages fly in the wind.
Background: teal to orange sunset sky with a big pale sun behind their heads, a large acacia tree at the far left edge with leaves along the top left, green campus lawn, a small red and yellow jeepney far away at the right.
Layout: the couple takes up only the middle third of the width; their heads start below the upper third of the image. The upper third is open sky. The areas left and right of the couple are open, simple sky and lawn. The bottom tenth is plain grass.""",
'itlog':"""Scene: slapstick Christmas comedy. Three grown Filipino men are the yolks of three fried eggs in one giant black frying pan: only their big caricature heads and necks rise out of the glossy egg whites. Left: chubby man in his thirties in a blue baseball cap, sideways glance, gritted teeth. Centre, largest: man in his forties with a thick moustache and pomaded hair, wide-eyed alarm, mouth open yelling. Right: bald, thin man in his fifties with big ears, worried squint. Sweat drops, steam curling up, hot oil splashing. Normal human skin colours with a warm yellow glow.
Background: bold painted sunburst of yellow and orange rays.
Layout: the pan is seen from slightly above, wide across the lower half, its handle going off the right edge. The heads sit in the middle band of the image. The upper quarter is only sunburst, empty. The front rim of the pan at the bottom centre is plain black metal. The far left and far right edges are only sunburst.""",
'kamao':"""Scene: 1970s Hong Kong style kung fu comedy. Right of centre, a noodle cook in his forties with a topknot, drooping moustache, fierce comic snarl and one raised eyebrow, white cook's jacket with rolled sleeves and a red headband, throws a punch straight at the viewer: his gigantic foreshortened fist fills the middle right of the image, with detailed knuckles, his furious face just above and behind it. An explosive yellow starburst behind him, impact lines. In the lower left corner a big white bowl with a blue rim, steaming noodles whipping up out of it and chopsticks flying.
Background: bold painted red and orange sunburst rays.
Layout: man and fist stay between 50% and 85% of the width. The upper left half of the image is only red and orange rays, completely empty. The right 12% of the image is empty rays. Head fully visible, not cut off at the top.""",
'diwata':"""A picture split by one straight vertical line into two separate scenes.
LEFT 40% of the image, a tall portrait: a proud volcano goddess from Filipino legend, a commanding woman in her thirties, seen from the waist up, three-quarter view, chin raised, intense stare, one arched eyebrow, long black hair whipping in hot wind, a headdress made of living orange flames, thick gold collar, green handwoven one-shoulder wrap with yellow and white stripes, gripping a wooden spear with a steel point. Lit from below by lava glow. Plain warm orange background. No tiara, no star, no superhero costume.
RIGHT 60% of the image, a wide landscape: a purple volcano erupting with a huge burst of yellow and orange lava and black smoke under a red-orange sky, and in the foreground five terrified Filipino villagers, big-headed caricatures, running towards us and to the right with arms in the air: a farmer with a straw hat, a lola lifting her skirt, a fat man carrying a rooster, a thin man with a cooking pot on his head, a woman carrying a sack."""}
M="npm exec --yes --package=meshy-cli@0.4.0 -- meshy".split()
for k,v in S.items():
    f=f'meshy/{k}.submit.json'
    if os.path.exists(f): print(k,'already sent'); continue
    r=subprocess.run(M+['text-to-image','create','--ai-model','nano-banana-2','--aspect-ratio','16:9','--prompt',ST+v+EN,'--async','--output-schema','v1','--format','json','--no-update-check'],capture_output=True,text=True)
    open(f,'w').write(r.stdout); print(k,json.loads(r.stdout)['ok'])
