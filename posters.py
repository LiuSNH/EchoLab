"""Original offline SVG illustrations. The artwork never affects sampling."""
from random import Random

def city():
    rng = Random(71)
    layers = []
    for y, color in [(270, '#957ea9'), (310, '#695e94'), (344, '#454879')]:
        for x in range(-15, 1050, 30):
            w, h = rng.randint(26,65), rng.randint(24,143)
            layers.append(f'<path d="M{x} {y}v-{h}h{w}v{h}z" fill="{color}"/>')
            for j in range(5, h, 13):
                if rng.random() < .72:
                    layers.append(f'<path d="M{x+6} {y-j}h{w-14}" stroke="#ffe3ae" stroke-width="3" opacity=".45" stroke-dasharray="6 4"/>')
    return ''.join(layers)


def metro():
    windows = ''
    for i in range(13):
        x=520+i*45
        y=248-(x-520)*.126
        h=34+(x-520)*.065
        windows+=f'<path d="M{x} {y}l32 -4v{h+2}l-32 2z" fill="#323563"/><path d="M{x+3} {y+4}l25 -3v5l-25 3z" fill="#ffbc82"/>'
        if i%3==1:
            windows+=f'<path d="M{x-6} {y-7}v{h+37}m44 0v-{h+43}" stroke="#64628b" stroke-width="2"/>'
    return f"""
    <circle cx="636" cy="153" r="99" fill="#fff0bd"/>
    <path d="M0 186Q140 134 300 173T620 168L475 205H0M639 194l144-60 128 31 91-42v156H620" fill="#b089ad"/>
    {city()}
    <path d="M0 334L1000 291V450H0Z" fill="#47446d"/>
    <path d="M0 332L1000 351V450H0Z" fill="#efa680"/>
    <path d="M182 329L901 450H595Z" fill="#facb87"/>
    <path d="M0 338L1000 362M0 333L1000 329" stroke="#955f70" stroke-width="5"/>
    <path d="M0 12L1000 69L1000 0H0M0 32L443 0L0 160Z" fill="#1d2242"/>
    <path d="M0 185L498 0H437L0 158Z" fill="#3b3452"/>
    <path d="M15 147L349 32" stroke="#ffca87" stroke-width="9"/>
    <path d="M105 73V362M121 74V360M355 18V181M568 0V109" stroke="#232748" stroke-width="11"/>
    <path d="M442 155L1000 50M540 187L1000 107M762 0V205M692 111L942 61" stroke="#514165" stroke-width="4" fill="none"/>
    <g transform="rotate(-6 255 155)">
    <rect x="122" y="91" width="363" height="112" rx="5" fill="#191d38"/>
    <rect x="132" y="101" width="91" height="92" rx="4" fill="#ffce63"/>
    <path d="M152 173L202 123M153 123H202V171" fill="none" stroke="#1d203d" stroke-width="12"/>
    <text x="247" y="148" fill="white" font-size="35" font-weight="700">出口</text><text x="248" y="181" font-size="25" fill="#ffce63" letter-spacing="6">EXIT</text>
    <text x="376" y="178" font-size="84" font-weight="800" fill="#ffcf61">A</text></g>
    <path d="M435 301V275Q442 245 473 239L1000 145V321L480 329L436 315Z" fill="#ffe5c1"/>
    <path d="M458 247L1000 151V169L491 247Z" fill="#f6b490"/>
    <path d="M442 293Q440 255 459 250L496 247L492 291Z" fill="#353358"/>
    <path d="M447 285L450 266L489 262V282Z" fill="#7b6992"/>
    <path d="M436 297L1000 256V281L436 308Z" fill="#d95046"/>
    {windows}
    <path d="M433 318L1000 294V324L443 331Z" fill="#312d50"/>
    <path d="M502 248L1000 171" stroke="#ac737b" stroke-width="4"/>
    <path d="M430 311l15 -1m23 0h13" stroke="#fff6cb" stroke-width="6"/>
    <path d="M0 414L1000 427V450H0" fill="#262743"/>
    <path d="M0 410L1000 404M0 424L1000 421" fill="none" stroke="#ffce63" stroke-width="7" stroke-dasharray="22 8"/>
    <path d="M0 346L286 345L114 451H0Z" fill="#29294d" opacity=".9"/>
    <path d="M780 348L900 450M494 338L626 450M0 385L1000 394" stroke="#573e5b" stroke-width="2" opacity=".65"/>
    """


def poster(topic, turn):
    rng = Random(55)
    stars = ''.join(f'<circle cx="{rng.randrange(1000)}" cy="{rng.randrange(440)}" r="{rng.choice([1,1,2,3])}" fill="white" opacity=".7"/>' for _ in range(125))
    if topic == 'Design':
        art = metro()
    elif topic == 'Science':
        art = stars+'''<circle cx="672" cy="218" r="175" fill="url(#planet)"/>
        <path d="M516 158C204 250 226 422 659 312S1137 74 831 138" stroke="#faddaf" stroke-width="29" fill="none"/>
        <path d="M510 180C142 304 286 457 710 324S1197 32 823 111" stroke="#ffb97c" stroke-width="3" fill="none"/>
        <circle cx="228" cy="134" r="42" fill="url(#planet)"/><circle cx="873" cy="379" r="19" fill="#f7d8a3"/>
        <path d="M0 397L93 361 199 419 353 369 546 448 715 415 809 429 1000 366V450H0" fill="#151534"/>'''
    elif topic == 'Music':
        grooves=''.join(f'<circle cx="649" cy="222" r="{r}" stroke="#564675" stroke-width="2" fill="none"/>' for r in range(96,320,9))
        art=f'''<circle cx="649" cy="222" r="320" fill="#16182e"/>{grooves}
        <path d="M649 222L945 94A320 320 0 0 1 966 295Z M649 222L353 350A320 320 0 0 1 332 149Z" fill="#9d92ba" opacity=".23"/>
        <circle cx="649" cy="222" r="92" fill="#ff755a"/><circle cx="649" cy="222" r="66" fill="#ffb356"/><circle cx="649" cy="222" r="10" fill="#252642"/>
        <path d="M915 -5L904 174L767 346" stroke="#fcccb1" stroke-width="23" fill="none"/><path d="M795 308L747 365" stroke="#f8f8d5" stroke-width="44"/>
        <circle cx="235" cy="291" r="45" fill="#ffdc9b"/><circle cx="235" cy="165" r="45" fill="#ef583f"/>'''
    elif topic == 'Food':
        art='''<path d="M130 450L475 0H905L591 450" fill="#ffc567"/>
        <circle cx="560" cy="238" r="221" fill="#fcf3d8"/><circle cx="560" cy="238" r="185" fill="#295d58"/><circle cx="560" cy="238" r="165" fill="#ffdc91"/>'''
        for x,y in [(504,178),(633,249),(485,319)]:
            art+=f'<circle cx="{x}" cy="{y}" r="65" fill="#dc4934"/><path d="M{x} {y}l-31 -20 28 5 10-24 4 25 27 8-27 6-13 23z" fill="#37684a"/>'
        art+='<path d="M750 438l124-431M786 447L911 14" stroke="#67362c" stroke-width="14"/>'
    elif topic == 'Sport':
        art='<path d="M-90 449V400Q-90 33 362 33H1010V449Z" fill="#d74e43"/>'
        for n in range(8):
            y=44+n*42
            art+=f'<path d="M{n*51} 460 Q{n*52} {y} 505 {y}H1000" stroke="#ffe4bf" stroke-width="5" fill="none"/>'
        art+='<path d="M618 34V398M629 34V398" stroke="#fff9db" stroke-width="5"/><path d="M830 0L603 449H1000V0" fill="#482e6d" opacity=".35"/>'
    else:
        art='''<circle cx="752" cy="148" r="104" fill="#ffdf96"/>
        <path d="M0 172L207 78 317 185 517 41 803 235 1000 79V450H0" fill="#57749e"/>
        <path d="M356 159L517 41 675 149 565 109 546 133 491 102Z" fill="#ffebdc"/>
        <path d="M0 141L298 311 482 204 678 353 1000 169V450H0" fill="#285978"/>
        <path d="M0 258L297 336 697 329 1000 267V450H0" fill="#51afa6"/>
        <path d="M0 252L420 412 691 450H0M1000 219L768 395 650 450H1000" fill="#193e50"/>
        <path d="M572 242V383H504Z" fill="#fff4d6"/><path d="M586 265V383H639Z" fill="#f6945b"/><path d="M493 392H657L629 410H514Z" fill="#172c48"/>'''
    c1,c2={'Design':('#7569c1','#ffaba0'),'Music':('#fc7664','#9a73bd'),'Sport':('#247c6d','#344975'),'Travel':('#79bfde','#ffceb6'),'Food':('#faa256','#c35942')}.get(topic,('#182158','#7367bd'))
    return f'''<svg class="poster" viewBox="0 0 1000 450" preserveAspectRatio="xMidYMid slice" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
    <defs><linearGradient id="sky" x2=".25" y2="1"><stop stop-color="{c1}"/><stop offset=".55" stop-color="{c2}"/><stop offset="1" stop-color="#ffe5a4"/></linearGradient>
    <radialGradient id="planet" cx=".74" cy=".23" r=".8"><stop stop-color="#ffe8bd"/><stop offset=".49" stop-color="#ee8169"/><stop offset=".9" stop-color="#702c6d"/><stop offset="1" stop-color="#2a205c"/></radialGradient>
    <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".68" numOctaves="2" stitchTiles="stitch"/></filter></defs>
    <rect width="1000" height="450" fill="url(#sky)"/><g style="filter:hue-rotate({(turn%4)*6}deg)">{art}</g>
    <rect width="1000" height="450" filter="url(#grain)" opacity=".12" style="mix-blend-mode:soft-light"/></svg>'''
