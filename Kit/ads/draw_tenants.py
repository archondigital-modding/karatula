"""Small signs of upstairs tenants: python draw_tenants.py -> signs/ten_*.png. None of them is a real office."""
import os
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
# key: (lines, small line, background, letters, font)
TEN = {"malabanan": (("MALABANAN", "Strategic Communications"), "PR • MEDIA • DAMAGE CONTROL", "#10243f", "#ffffff", "Poppins"), "tatay": (("TATAY-IN-LAW", "OFFICE"), "ATTORNEY • NOTARY • SERMON", "#f4ecd8", "#5b1a16", "Lora"),
       "notaryo": (("NOTARYO",), "AFFIDAVIT ₱100", "#ffffff", "#c81f25", "Anton"), "japan": (("JAPAN AGENCY",), "NOW HIRING • WALK-IN", "#ffffff", "#1b2a6b", "Anton"),
       "caregiver": (("CAREGIVER",), "TRAINING • ENROLL NOW", "#0f8a7e", "#ffffff", "Anton"), "nursing": (("NURSING REVIEW",), "BOARD EXAM • NEW BATCH", "#1667b7", "#ffe14d", "Anton")}
FIT = """()=>document.fonts.ready.then(()=>document.querySelectorAll('.fit').forEach(t=>{const [x0,y0,x1,y1]=t.dataset.b.split(',').map(Number);let s=100;t.setAttribute('font-size',s);const c=document.createElement('canvas').getContext('2d');const m=()=>{c.font=`${t.getAttribute('font-weight')||400} ${s}px "${t.getAttribute('font-family')}"`;const q=c.measureText(t.textContent);return [t.getComputedTextLength(),q.actualBoundingBoxAscent,q.actualBoundingBoxDescent]};let [w,a,d]=m();s*=Math.min((x1-x0)/w,(y1-y0)/(a+d));t.setAttribute('font-size',s);[w,a,d]=m();t.setAttribute('x',(x0+x1)/2-w/2);t.setAttribute('y',(y0+y1)/2+(a-d)/2)}))"""
t = lambda s, box, font, fill, wt=700: f'<text class="fit" data-b="{box}" font-family="{font}" font-weight="{wt}" fill="{fill}">{s}</text>'


def main():
    out = []
    for k, (lines, small, bg, fg, font) in TEN.items():
        wt = 400 if font == "Anton" else 700; body = t(lines[0], "24,18,576,138" if len(lines) == 1 else "24,16,576,88", font, fg, wt) + (t(lines[1], "40,98,560,142", font, fg, wt) if len(lines) > 1 else "") + t(small, "40,156,560,184", "Poppins", fg)
        out.append(f'<svg id="ten_{k}" width="600" height="200" viewBox="0 0 600 200"><rect width="600" height="200" fill="{bg}"/><rect x="6" y="6" width="588" height="188" fill="none" stroke="{fg}" stroke-width="4"/>{body}</svg>')
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport=dict(width=1000, height=1700)); pg.set_content("<style>body{margin:0}svg{display:block}</style>" + "".join(out)); pg.wait_for_timeout(300); pg.evaluate(FIT)
        for k in ["ten_" + k for k in TEN]: pg.locator("#" + k).screenshot(path=f"{HERE}/signs/{k}.png")
        b.close()


if __name__ == "__main__": main()
