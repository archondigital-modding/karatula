import subprocess,json,re
P="""A real hand-painted Manila cinema billboard from the 1980s, painted by a commercial sign artist on canvas, for a slapstick Filipino comedy film. Only the painting, flat and straight-on, filling the frame edge to edge.

Style: old Filipino komedya movie-ad caricature. Oversized heads with realistically painted, expressive faces on smaller running bodies, exaggerated features, confident draftsmanship. Realistic human eyes with eyelids. NOT a cartoon, NOT round googly eyes, NOT thick even black outlines, not digital, not airbrushed, not 3D. Thick enamel paint with visible flat-brush strokes, ochre and orange skin, deep brown hard-edged shadows, saturated colours, looser brushwork in clothes.

Scene: two adults in a full-tilt chase, BOTH running from left to right, seen from the side in three-quarter view, bodies leaning right, long strides, feet off the ground.
In front, right of centre: a skinny Filipino man, clearly an adult of about 28, thin moustache, messy black hair blown back, bulging-eyed panic and a sheepish grin, looking back over his shoulder at her, white office shirt half untucked, red necktie flying behind him, dark trousers, one shoe coming off.
Behind him, left of centre: his landlady, a glamorous curvy Filipina in her late 40s with a full-figured hourglass silhouette and large bust, huge teased 1980s hairdo, big gold hoop earrings, bold red lipstick, arched eyebrow and a determined grin, wearing a fitted leopard-print wrap dress to the knee with a modest neckline and red high heels. One arm reaches out to grab his flying necktie, the other holds up a small blank rent notebook. Fully dressed, comic and good-humoured, not sexual.
Both faces are invented and must not resemble any real actor or celebrity.

Layout: bare off-white canvas background with one large loose yellow brushed oval behind the figures, a few dust puffs and speed strokes at the left. The two figures together occupy only the middle half of the width and the upper three quarters of the height, nothing cut off. The left quarter, the right quarter and the bottom quarter are empty off-white canvas.

No text, letters, numbers, logos, watermarks or signatures anywhere."""
M="npm exec --yes --package=meshy-cli@0.4.0 -- meshy".split()
r=subprocess.run(M+['text-to-image','create','--ai-model','nano-banana-2','--aspect-ratio','16:9','--prompt',P,'--async','--output-schema','v1','--format','json','--no-update-check'],capture_output=True,text=True)
open('meshy/boy.submit.json','w').write(r.stdout); d=json.loads(r.stdout); print(d['ok'],d.get('error'))
