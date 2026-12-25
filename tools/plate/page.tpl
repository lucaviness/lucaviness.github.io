<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <meta name="description" content="Luca Caviness, drawn as an approach plate.">
    <title>Luca Caviness</title>
    <meta property="og:type" content="website">
    <meta property="og:url" content="https://www.lucaviness.com/">
    <meta property="og:title" content="Luca Caviness">
    <meta property="og:description" content="Luca Caviness, drawn as an approach plate.">
    <meta property="og:image" content="https://www.lucaviness.com/files/preview.png">
    <meta property="og:image:width" content="1200">
    <meta property="og:image:height" content="630">
    <meta property="og:image:alt" content="The top of an approach plate for Luca Caviness, over the San Francisco Bay Area">
    <meta name="twitter:card" content="summary_large_image">
    <script>
        // Keep the night chart on through a reload; set before the page draws so it doesn't flash white
        try { if (sessionStorage.getItem('night') === 'true') document.documentElement.classList.add('night'); } catch {}
    </script>
    <link rel="icon" href="files/paper-airplane.svg" type="image/svg+xml">
    <link rel="stylesheet" href="css/plate.css?v=11">
</head>

<body>
    <div class="plate">
        <div class="sheet">
            <button class="ask" type="button" aria-expanded="false" aria-label="what is this?">{{ASK}}</button>
            {{PEN}}
            <header class="heading">
                <div>
                    <p class="ident">LUCA/LWC</p>
                    <p class="place">BAY AREA, CALIF</p>
                </div>
                <div class="brand">
                    <p class="word"><button class="plane" type="button" aria-label="Night chart" aria-pressed="false"><svg viewBox="0 0 80 44" aria-hidden="true"><path d="M0 26L80 0L50 24z"/><path d="M0 26L50 24L44 44z" fill="#8a8a8a"/><path d="M0 26L53 25L72 36z"/></svg></button>LUCAVINESS</p>
                    <p class="index">24 DEC 26 <b>11-1</b></p>
                </div>
                <div class="right">
                    <h1>LUCA CAVINESS</h1>
                    <p class="proc">ILS or LOC Rwy 12</p>
                </div>
            </header>

            <main class="frame">
                <p class="side strip" style="top: 9em" aria-hidden="true"><span>BRIEFING STRIP</span></p>
                <nav class="comms" aria-label="Contact">
                    <svg class="pen narrow mark" viewBox="0 0 1116 40" preserveAspectRatio="none" aria-hidden="true"><path style="{{MARK}}" d="M10 8.4C156.2 5.2 346 6.8 535.7 5.2C736.6 3.6 926.3 6 1101.5 4L1109.3 13.6L1103.7 23.2L1107.1 33.2C915.1 35.2 714.2 33.2 524.5 35.2C334.8 36.4 167.4 34.4 14.5 36.4L7.8 26.4L13.4 17.6Z"/></svg>
                    <div class="cell"><a class="v" href="https://lucandjeremi.substack.com" target="_blank" rel="noopener noreferrer">Newsletter</a></div>
                    <div class="cell"><a class="v" href="https://x.com/lucaviness" target="_blank" rel="noopener noreferrer">Twitter</a></div>
                    <div class="cell"><a class="v" href="https://www.linkedin.com/in/lucaviness/" target="_blank" rel="noopener noreferrer">LinkedIn</a></div>
                    <div class="cell"><a class="v" href="mailto:lucacaviness@gmail.com">Email</a></div>
                </nav>

                <section class="brief" aria-label="Briefing">
                    <div>
                        <div class="facts">
                            <div class="cell"><span class="k">LOC</span><span class="k">ILWC</span><span class="v">111.9</span></div>
                            <div class="cell"><span class="k">Final</span><span class="k">Apch Crs</span><span class="v">116°</span></div>
                            <div class="cell"><span class="k">GS</span><span class="k"><b>BEARS</b></span><span class="v">1800′<small>(1791′)</small></span></div>
                            <div class="cell"><span class="k">ILS</span><span class="k">DA(H)</span><span class="v">209′<small>(200′)</small></span></div>
                            <div class="cell elev"><p>Apt Elev&ensp;9′</p><p>TDZE&ensp;9′</p></div>
                        </div>
                        <div class="missed">
                            <p><b>MISSED APCH:</b> Climbing RIGHT turn to 5000′ direct SAU VOR, then on <span style="white-space: nowrap">R-303</span> to MTTAM/D4.6 and hold until end of civil twilight.</p>
                        </div>
                        <div class="notes" role="group" aria-label="Notes">
                            <ul><li>Alt Set: INCHES</li><li>Trans level: FL 180</li><li>Trans alt: 18000′</li></ul>
                            <p>DME required. From MAINE: RNAV 1-GPS required.</p>
                            <ol><svg class="pen loop" viewBox="0 0 712 40" preserveAspectRatio="none" aria-hidden="true">{{LOOP}}</svg><li>1. Private pilot, instrument rated.</li> <li>2. Operations Research and Public Policy at UC Berkeley.</li> <li>3. Incoming consultant at Bain &amp; Company.</li> <li>4. Ultimate, trumpet, orienteering.</li></ol>
                        </div>
                    </div>
                    <div class="msa">{{MSA}}</div>
                </section>

                <section class="plan" aria-label="Plan view">
                    {{PLANW}}
                    {{MAPPEN}}
                    <button class="morse" type="button" style="left: 72.4%; top: 60%; width: 26.5%; height: 5.54%" data-ident="ILWC" aria-label="Play the ILWC Morse code"></button>
                    <button class="morse" type="button" style="left: 77.24%; top: 70.89%; width: 17.56%; height: 4.95%" data-ident="OAK" aria-label="Play the OAK Morse code"></button>
                    <button class="morse" type="button" style="left: 2.69%; top: 55.05%; width: 17.56%; height: 4.95%" data-ident="SAU" aria-label="Play the SAU Morse code"></button>
                </section>

                <section class="profile" aria-label="Profile view: how I got here">
                    {{PROFILE}}
                    <ol class="fixes">
                        <li style="--i:0"><b>MAINE</b><span>Maine</span></li>
                        <li style="--i:1"><b>SNRAF</b><span>San Rafael</span></li>
                        <li style="--i:2"><b>SIMMS</b><span>Flight sims in middle school</span></li>
                        <li style="--i:3"><b>BEARS</b><span>UC Berkeley, OR and policy</span></li>
                        <li style="--i:4"><b>BAINN</b><span>Bain &amp; Company</span></li>
                    </ol>
                </section>

                <section class="conv" aria-hidden="true">
                    <table>
                        <tr><th>Gnd speed-Kts</th><td>70</td><td>90</td><td>100</td><td>120</td><td>140</td><td>160</td></tr>
                        <tr><th>GS <span>2.75°</span></th><td>340</td><td>438</td><td>486</td><td>584</td><td>681</td><td>778</td></tr>
                        <tr><th class="map-at"><i>MAP at D0.9 OAK or</i></th><td></td><td></td><td></td><td></td><td></td><td></td></tr>
                        <tr><th class="map-at"><i>BEARS to MAP</i> <span>6.0</span></th><td>5:09</td><td>4:00</td><td>3:36</td><td>3:00</td><td>2:34</td><td>2:15</td></tr>
                    </table>
                    <div></div>
                    <div class="lights"><svg viewBox="0 0 448 415"><text x="155" y="68" font-size="70" text-anchor="middle">MALSR</text><path d="M105 82h100v40h-100z"/><path d="M141 138h28M141 169h28M141 201h28M141 233h28M141 265h28M141 298h28M141 330h28M105 265h28M177 265h28" stroke="#000" stroke-width="9"/><path d="M150 363h10M150 397h10" stroke="#000" stroke-width="10"/><text x="232" y="216" font-size="70">PAPI</text></svg></div>
                    <div><span class="big">5000′</span><svg class="turn" viewBox="0 0 60 44"><path d="M10 42V24q0 -10 10 -10H36" fill="none" stroke="#000" stroke-width="5"/><path d="M56 14L34 4L39 14L34 24z"/></svg><span class="sm rt">RT</span></div>
                    <div class="on"><svg class="split" aria-hidden="true"><line x1=".1em" x2=".1em" y1="0" y2="100%" stroke="#000" stroke-width=".2em" stroke-dasharray=".6em .45em"/></svg><i>on</i><span class="sm">SAU</span><span class="big">116.2</span><span class="big">R-303</span></div>
                    <div><span class="big" style="font-size: 2.5em">MTTAM</span></div>
                </section>

                <p class="side" style="bottom: -.4em"><span>TERPS AMEND 1&emsp;10 OCT 2026</span></p>
                <section class="mins" aria-label="Landing minimums">{{MINS}}</section>
            </main>

            <footer class="foot">
                <p>CHANGES: Missed approach, notes, minimums.</p>
                <p>© LUCAVINESS, 2026. NOT FOR NAVIGATION.</p>
            </footer>
        </div>
    </div>
    <script>
        // The paper airplane switches between the day and night chart
        const plane = document.querySelector('.plane');
        const root = document.documentElement;
        plane.setAttribute('aria-pressed', root.classList.contains('night'));
        plane.addEventListener('click', () => {
            const flip = () => {
                const night = root.classList.toggle('night');
                plane.setAttribute('aria-pressed', night);
                try { sessionStorage.setItem('night', night); } catch {}
            };
            const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
            if (document.startViewTransition && !still) document.startViewTransition(flip); else flip();
        });

        // "what is this?" shows and hides the handwritten notes
        const ask = document.querySelector('.ask');
        ask.addEventListener('click', () => {
            const open = root.classList.toggle('explained');
            ask.setAttribute('aria-expanded', open);
            ask.ariaLabel = open ? 'hide' : 'what is this?';
        });

        // The ILS, OAK and SAU boxes play their Morse code, at the 1020 Hz tone real stations use. Tap again to stop.
        const MORSE = { I: '..', L: '.-..', W: '.--', C: '-.-.', O: '---', A: '.-', K: '-.-', S: '...', U: '..-' };
        const DOT = 0.12;
        let audio, playing;
        const stop = () => { if (playing) { playing.tone.onended = null; playing.tone.stop(); playing = null; } };
        for (const box of document.querySelectorAll('.morse')) {
            box.addEventListener('click', () => {
                const again = playing?.box === box;
                stop();
                if (again) return;
                audio ??= new (window.AudioContext || window.webkitAudioContext)();
                audio.resume();
                const tone = audio.createOscillator(), key = audio.createGain();
                tone.frequency.value = 1020;
                key.gain.value = 0;
                tone.connect(key).connect(audio.destination);
                let t = audio.currentTime + 0.08;
                for (const letter of box.dataset.ident) {
                    for (const mark of MORSE[letter]) {
                        const end = t + (mark === '-' ? 3 : 1) * DOT;
                        key.gain.setTargetAtTime(0.16, t, 0.003);
                        key.gain.setTargetAtTime(0, end, 0.003);
                        t = end + DOT;
                    }
                    t += 2 * DOT;
                }
                tone.start();
                tone.stop(t);
                playing = { box, tone };
                tone.onended = () => { playing = null; };
            });
        }
    </script>
</body>

</html>
