"""Writes the children's path "Young explorers" (#young) into Main.dc.html, between markers: the template with the pictures
from young_art.py, the CSS, and the texts with the code that reads them aloud. Run it after any change here.

A stop: id, the full lesson it leads to, and its texts. steps go with the drawings in young_art.STEPS; the last drawing there
belongs to `see`. ans: the three answers in the order shown; right: which of them is right, from 0.
"""
import re

import young_art as art
from lessonkit import P

STOPS = r"""[
  { id: 'wing', lesson: 'lift', q: t('How does a heavy aeroplane stay up?'),
    p: [t('The wings do the work.'), t('As the aeroplane races forward, each wing bends the air down. When you push air down, the air pushes you up.'), t('That push is called lift.')],
    alt: t('An airliner flies along. Dots show the air, which bends down behind the wing. An arrow points up.'),
    need: t('A spoon and a tap'), mins: 5, grown: '',
    steps: [t('Turn on the tap. Make the stream thin.'), t('Hold the spoon loosely by the end of its handle.'), t('Touch the water with the round back of the spoon.')], note: t('Wipe up the splashes when you are done.'),
    see: t('The water bends around the spoon, and the spoon is pulled into the water. A wing bends air in the same way.'),
    ask: t('Which way does a wing push the air?'), ans: [t('Up to the sky'), t('Down to the ground'), t('Nowhere')], right: 1 },
  { id: 'push', lesson: 'engines', q: t('What pushes an aeroplane forward?'),
    p: [t('A jet engine takes in air at the front and shoots it out at the back, very fast.'), t('The air goes back, so the aeroplane goes forward.'), t('A propeller does the same with a lot of air.')],
    alt: t('A jet engine under a wing, cut open. Air goes in at the front and shoots out at the back. An arrow points forward.'),
    need: t('String, a straw, tape, a balloon and two chairs'), mins: 10, grown: t('Do this with a grown-up. The grown-up blows up the balloon and throws away the pieces if it bursts. Small children can choke on them.'),
    steps: [t('Thread the string through the straw. Tie it tight between two chairs.'), t('The grown-up blows up the balloon and holds it shut.'), t('Tape the balloon to the straw. Keep holding it shut.'), t('Let go!')], note: '',
    see: t('The air rushes out at the back. The balloon shoots forward.'),
    ask: t('The air shoots out at the back. Which way does the aeroplane go?'), ans: [t('Forward'), t('Backward'), t('Down')], right: 0 },
  { id: 'steer', lesson: 'axes', q: t('How does a pilot steer in the sky?'),
    p: [t('There are no roads up there.'), t('The pilot moves small flaps on the wings and the tail.'), t('A flap turns the air a little, and the air pushes the aeroplane round.')],
    alt: t('An aeroplane from behind. A flap on one wing goes up and one on the other wing goes down. Then the aeroplane leans over.'),
    need: t('A sheet of paper'), mins: 10, grown: '',
    steps: [t('Fold a paper plane.'), t('Bend both back edges up a little. Throw it.'), t('Now bend them both down. Throw it again.'), t('Bend one up and one down. Throw it once more.')], note: t('Make sure nobody stands in the way.'),
    see: t('Up lifts the nose. Down drops the nose. One of each makes it roll and turn.'),
    ask: t('What does a pilot move to steer?'), ans: [t('The wheels'), t('The windows'), t('Small flaps')], right: 2 },
  { id: 'float', lesson: 'balloon', q: t('How does a balloon fly without wings?'),
    p: [t('Warm air is lighter than cold air.'), t('A burner heats the air inside the balloon.'), t('When the balloon with its warm air weighs less than the cold air it pushes away, it rises.')],
    alt: t('A hot-air balloon stands near a church and some trees. The burner lights and the balloon rises. An arrow points up.'),
    need: t('Paper, children’s scissors, tape, a thread and a warm radiator'), mins: 15, grown: t('Do this with a grown-up. The grown-up hangs the paper up. Never use a candle or a cooker.'),
    steps: [t('Cut a paper circle into a spiral.'), t('Tape a thread to the middle.'), t('The grown-up hangs it high above the warm radiator. Wait and watch.')], note: '',
    see: t('The warm air goes up and turns the spiral.'),
    ask: t('What does warm air do?'), ans: [t('It goes down'), t('It goes up'), t('It stands still')], right: 1 },
  { id: 'spin', lesson: 'heli', q: t('How can a helicopter stand still in the air?'),
    p: [t('Its long blades are wings that spin.'), t('They push air down all the time, even when the helicopter does not move.'), t('So it can hover like a bee.')],
    alt: t('A helicopter hovers over a meadow. Dots show the air going down from its blades. The grass bends outwards.'),
    need: t('A strip of paper, children’s scissors and a paper clip'), mins: 10, grown: '',
    steps: [t('Cut the strip down the middle, but only halfway.'), t('Fold one blade to the front and one to the back.'), t('Put the paper clip on the bottom.'), t('Hold it up as high as you can reach. Let it drop.')], note: t('Stay on the floor: do not climb on a chair or lean out of a window.'),
    see: t('The air pushes on the blades and makes them spin. The paper falls slowly.'),
    ask: t('What are the blades of a helicopter?'), ans: [t('Wings that spin'), t('Big fans to cool the pilot'), t('Umbrellas')], right: 0 },
  { id: 'water', lesson: 'seaplane', q: t('Can an aeroplane land on water?'),
    p: [t('Some can. They stand on two floats, like little boats.'), t('A float pushes water away, and the water holds it up.'), t('To take off, the aeroplane skims over the water until its wings can lift it.')],
    alt: t('A floatplane skims over a lake on its two floats. Water sprays up behind them. Then the aeroplane lifts off.'),
    need: t('Kitchen foil, coins and a bowl of water'), mins: 15, grown: '',
    steps: [t('Make a small boat from foil. Let it float.'), t('Put coins in it, one by one, until it sinks.'), t('Make a wider boat. Fold up its sides. Try again.')], note: t('Keep the coins away from small children. Wipe the floor when you are done.'),
    see: t('The wider boat pushes more water away, so it carries more coins.'),
    ask: t('What holds a floatplane up on the water?'), ans: [t('Its wheels'), t('Its windows'), t('Its floats')], right: 2 },
]"""

JS = r"""const YOUNG_N = @N@;   // #young/end, the last page, is stop YOUNG_N + 1
const YOUNG = () => @STOPS@;
// Reads a page aloud, only with a voice that lives on this device: a remote voice would send the text to another service.
// No such voice in the right language: no button. Nothing is stored.
const READ = {
  run: 0,
  odd: /^(Albert|Bad News|Bahh|Bells|Boing|Bubbles|Cellos|Good News|Jester|Organ|Superstar|Trinoids|Whisper|Wobble|Zarvox|Fred|Junior|Kathy|Ralph|Eddy|Flo|Grandma|Grandpa|Reed|Rocko|Sandy|Shelley)\b/,
  pick(list, lang){
    const own = Array.from(list || []).filter((v) => v.localService === true && String(v.lang).toLowerCase().split(/[-_]/)[0] === lang), good = own.filter((v) => !READ.odd.test(v.name));
    const home = { en: 'en-gb', tr: 'tr-tr', nl: 'nl-nl', de: 'de-de' }[lang], at = (v) => String(v.lang).toLowerCase().replace('_', '-') === home;
    return good.find((v) => v.default) || good.find(at) || good[0] || own[0] || null;
  },
  voice(){ try { return READ.pick(window.speechSynthesis.getVoices(), LANG); } catch (e) { return null; } },
  stop(){ READ.run++; try { window.speechSynthesis.cancel(); } catch (e) {} },
  // One utterance for each text: some browsers cut off long ones.
  say(texts, done){
    READ.stop();
    const me = READ.run, v = READ.voice(), L = texts.filter(Boolean), end = () => { if (me === READ.run) { READ.run++; done(); } };
    if (!v || !L.length) { done(); return; }
    READ.keep = L.map((x, i) => { const u = new SpeechSynthesisUtterance(x); u.voice = v; u.lang = v.lang; u.rate = 0.9; u.onerror = end; if (i === L.length - 1) u.onend = end; return u; });
    READ.keep.forEach((u) => window.speechSynthesis.speak(u));
  },
};
function youngTexts(Y, seen){ return [Y.q].concat(Y.p, [t('Try it yourself'), Y.grown, t('You need:') + ' ' + Y.need + '.'], Y.steps, [Y.note, t('What did you see?')], seen ? [Y.see] : [], [Y.ask]); }
// The way in, on the home page and above the lessons.
function youngBand(){ return { h: t('Young explorers'), p: t('Are you about 7 to 10? Six big questions about flying, with moving pictures and things to try at home.'), go: t('Start the trip'), img: youngArt('float') }; }
function youngArt(id){
  return artUrl('Y' + id, () => {
    const v = tplSvg('yg.is.' + id); if (!v) return '';
    v.setAttribute('width', '800'); v.setAttribute('height', '480');
    const c = document.createElementNS('http://www.w3.org/2000/svg', 'style'); c.textContent = '.yg-bank{transform:rotate(14deg)}.ax-ailL{transform:scaleY(-1)}.yg-rise{transform:translateY(-60px)}.yg-g0{transform:rotate(-24deg)}.yg-g1{transform:rotate(24deg)}'; v.prepend(c);
    return new XMLSerializer().serializeToString(v);
  });
}
// Everything the pages of the children's path show. s: the state; me: the page.
function youngView(s, me, look, optStyle){
  if (s.view !== 'young') return { is: {}, stops: [], opts: [], p: [], s: [], fly: [], t: {} };
  const all = YOUNG(), n = s.ystop, Y = all[n - 1], ok = !!Y && s.yans === Y.right, tried = s.yans !== null, next = all[n];
  const base = { is: {}, start: !n, stop: !!Y, end: n > all.length, fly: [], opts: [], p: [], s: [],
    stops: all.map((y, i) => ({ href: '#young/' + (i + 1), n: i + 1, q: y.q, img: youngArt(y.id), tag: y.grown ? t('With a grown-up') : t('On your own') })),
    t: { grownH: t('For grown-ups'), grown: [t('These stops are made for children of about 7 to 10, alone or with you.'), t('Each one has a picture, a few short sentences, something to try and one question. It takes about ten minutes.'), t('Some experiments need your help. The page says which.'), t('Nothing your child does here is stored. The menu at the top leads to the rest of the site, where the texts are longer.')] } };
  if (base.end) return Object.assign(base, { done: [t('You know what holds an aeroplane up, what pushes it and how it steers.'), t('You also know how balloons, helicopters and floatplanes do it.')], flyH: t('Now fly one yourself!'), again: t('Go round again'),
    fly: [['airliner', t('Airliner')], ['helicopter', t('Helicopter')], ['floatplane', t('Floatplane')]].map(([id, name]) => ({ name, href: '#fly/' + id, img: flyArt(id, 'clean') })) });
  if (!Y) return base;
  const is = {}; is[Y.id] = true;
  return Object.assign(base, { is, cls: 'yg-sc' + (s.yplay ? '' : ' paused'), alt: Y.alt, p: Y.p, s: Y.steps, need: Y.need, mins: tf('About {n} minutes', { n: Y.mins }), grown: Y.grown, hasGrown: !!Y.grown, note: Y.note, hasNote: !!Y.note, see: Y.see, seen: s.ysee, seenA: s.ysee ? 'true' : 'false', ask: Y.ask,
    openSee: () => me.setState({ ysee: !me.state.ysee }),
    canRead: s.yvoice, readL: s.yread ? t('Stop reading') : t('Read to me'), readI: s.yread ? '■' : '▶', read: () => me.youngRead(),
    moves: !CALM, playL: s.yplay ? t('Pause') : t('Play'), playI: s.yplay ? '❚❚' : '▶', play: () => me.setState({ yplay: !me.state.yplay }),
    opts: Y.ans.map((label, i) => { const [st, mark] = look(tried && s.yans === i, i === Y.right, s.yans === i); return { label, mark: mark && i !== Y.right ? '' : mark, style: optStyle(st) + 'font-size:19px;min-height:60px;', pick: () => { if (me.state.yans !== Y.right) me.setState({ yans: i }); } }; }),
    verdict: !tried ? '' : ok ? t('Yes, well done!') : t('Not quite. Try again.'),
    nextHref: next ? '#young/' + (n + 1) : '#young/end', nextK: next ? t('Next stop') : t('That was the last stop'), nextQ: next ? next.q : t('You made it round!'),
    more: t('Want to know more?'), moreHref: '#learn/' + Y.lesson, back: t('All stops'),
    t: Object.assign(base.t, { tryH: t('Try it yourself'), need: t('You need:'), did: t('What did you see?'), askH: t('One question for you') }) });
}
"""

CSS = art.CSS + (
    '.yg{display:flex;flex-direction:column;gap:28px;max-width:1080px;font-size:20px;line-height:1.5}.yg p,.yg h2{margin:0}.yg h2{font-family:Archivo,sans-serif;font-weight:800;font-size:28px;line-height:1.15}'
    '.yg-top{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:28px;align-items:center}.yg-pic{position:relative;border-radius:18px;overflow:hidden;background:#DCE6EA}.yg-say{display:flex;flex-direction:column;gap:14px;align-items:flex-start}'
    '.yg-btn{display:inline-flex;align-items:center;gap:10px;min-height:52px;padding:0 22px;border-radius:999px;border:2px solid #0B2233;background:#F7C95C;color:#0B2233;font-weight:700;font-size:19px}'
    '.yg-pause{position:absolute;left:10px;bottom:10px;min-width:48px;min-height:48px;border-radius:999px;border:2px solid #0B2233;background:#FFFDF8;color:#0B2233;font-weight:700;font-size:15px}'
    '.yg-box{display:flex;flex-direction:column;gap:18px;padding:26px 28px;border-radius:18px;background:#FFF1DC;border:1px solid #E8D3AE}.yg-need{display:flex;flex-wrap:wrap;gap:4px 24px}.yg-grown{padding:12px 16px;border-radius:12px;background:#FFFDF8;border-left:6px solid #B8441A;font-weight:600}'
    '.yg-steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}.yg-steps li,.yg-see{background:#FFFDF8;border-radius:14px;padding:12px 16px 16px;display:flex;flex-direction:column;gap:8px}.yg-steps svg,.yg-see svg{display:block;width:100%;height:auto;max-width:320px;align-self:center}'
    '.yg-no{display:inline-flex;align-items:center;justify-content:center;flex:none;width:34px;height:34px;border-radius:999px;background:#0B2233;color:#F3F0E8;font-weight:700;font-size:18px}'
    '.yg-steps li>div{display:flex;gap:12px;align-items:flex-start}.yg-see{flex-direction:row;align-items:center;gap:20px}.yg-see svg{flex:0 0 260px}.yg-opts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.yg-ver{min-height:30px;font-weight:700}'
    '.yg-next{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:20px 28px;border-radius:18px;background:#0B2233;color:#F3F0E8;text-decoration:none;font-weight:700;font-size:23px;line-height:1.25}.yg-next:hover{color:#F3F0E8;background:#1B3A50}.yg-next small{display:block;font-size:17px;color:#E9A26B;font-weight:600}.yg-lks{display:flex;flex-wrap:wrap;gap:4px 28px}.yg-lks a{display:inline-flex;align-items:center;min-height:48px;font-size:18px;font-weight:600}'
    '.yg-path{position:relative;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-auto-rows:1fr;gap:56px}.yg-path::before{content:"";position:absolute;left:15%;right:15%;top:calc(50% - 4px);border-top:9px dotted #B8441A}.yg-card::after,.yg-card:nth-child(4)::before{content:"";position:absolute;left:calc(100% + 2px);top:36%;width:56px;border-top:9px dotted #B8441A}.yg-card:nth-child(3)::after{left:calc(50% - 4px);top:calc(100% + 2px);width:0;height:28px;border-top:0;border-left:9px dotted #B8441A}.yg-card:nth-child(4)::before{left:calc(50% - 4px);top:-30px;width:0;height:28px;border-top:0;border-left:9px dotted #B8441A}.yg-card:last-child::after{display:none}.yg-card{position:relative;display:flex;flex-direction:column;border-radius:20px;background:#FFFDF8;border:2px solid #0B2233;color:#0B2233;text-decoration:none}.yg-card:hover{color:#0B2233;box-shadow:0 8px 20px rgba(11,34,51,.18)}'
    '.yg-card img{display:block;border-radius:17px 17px 0 0;width:100%;aspect-ratio:800/480;object-fit:cover}.yg-card>span{display:flex;gap:12px;padding:16px 18px 18px}.yg-card b{display:block;font-family:Archivo,sans-serif;font-weight:800;font-size:22px;line-height:1.2}.yg-card small{display:block;margin-top:6px;font-size:16px;color:#4A5A66}'
    '.yg a:focus-visible,.yg button:focus-visible{outline:4px solid #B8441A;outline-offset:3px}.yg-adult{font-size:16px;color:#33444F;padding:20px 24px;border-radius:14px;border:1px solid #D6CFBF;background:#FFFDF8;display:flex;flex-direction:column;gap:8px;max-width:760px}.yg-adult h2{font-size:20px;color:#0B2233}'
    '.yg-fly{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px}.yg-fly a{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:12px;padding:20px 18px;border-radius:18px;background:linear-gradient(#BFDDEB,#EEF6F8);border:2px solid #0B2233;color:#0B2233;text-decoration:none;font-weight:700;font-size:21px}.yg-fly img{width:100%;max-width:260px}'
    '.yg-band{display:grid;grid-template-columns:minmax(0,260px) minmax(0,1fr) auto;gap:24px;align-items:center;border-radius:18px;overflow:hidden;background:#FFF1DC;border:2px solid #0B2233;color:#0B2233;text-decoration:none;padding-right:26px}.yg-band:hover{color:#0B2233;box-shadow:0 8px 20px rgba(11,34,51,.16)}.yg-band:focus-visible{outline:4px solid #B8441A;outline-offset:3px}.yg-band img{display:block;width:100%;height:100%;min-height:150px;object-fit:cover}.yg-band b{display:block;font-family:Archivo,sans-serif;font-weight:800;font-size:27px;line-height:1.15}.yg-band>span>span{display:block;margin-top:6px;font-size:17px;line-height:1.45;max-width:560px}'
    '@media (max-width:820px){.yg-fly{grid-template-columns:minmax(0,1fr)}.yg-band{grid-template-columns:minmax(0,1fr);gap:14px;padding:0 0 18px}.yg-band img{height:auto;aspect-ratio:2/1;min-height:0}.yg-band>span,.yg-band>.yg-btn{margin:0 18px;justify-self:start}.yg{gap:22px}.yg-top,.yg-path{grid-template-columns:minmax(0,1fr);gap:18px}.yg-path{gap:40px;grid-auto-rows:auto}.yg-path::before,.yg-card:nth-child(4)::before{display:none}.yg-card::after,.yg-card:nth-child(3)::after{left:calc(50% - 4px);top:calc(100% + 2px);width:0;height:38px;border-top:0;border-left:9px dotted #B8441A}.yg-opts{grid-template-columns:minmax(0,1fr)}.yg-box{padding:20px 16px;margin:0 -4px}.yg-steps{grid-template-columns:minmax(0,1fr)}.yg-see{flex-direction:column;align-items:stretch}.yg-see svg{flex:none}.yg h2{font-size:25px}.yg-next{padding:18px 20px;font-size:21px}}'
)


def template():
    o = ['<sc-if value="{{isYoung}}" hint-placeholder-val="{{ false }}">\n<div class="yg">\n<sc-if value="{{yg.start}}" hint-placeholder-val="{{ false }}">\n',
         '<div class="yg-path"><sc-for list="{{yg.stops}}" as="c" hint-placeholder-count="3"><a class="yg-card" href="{{c.href}}"><img src="{{c.img}}" alt=""><span><i class="yg-no" style="font-style: normal">{{c.n}}</i><span><b>{{c.q}}</b><small>{{c.tag}}</small></span></span></a></sc-for></div>\n',
         '<section class="yg-adult"><h2>{{yg.t.grownH}}</h2><sc-for list="{{yg.t.grown}}" as="x" hint-placeholder-count="4"><p>{{x}}</p></sc-for></section>\n</sc-if>\n<sc-if value="{{yg.end}}" hint-placeholder-val="{{ false }}">\n<div><sc-for list="{{yg.done}}" as="x" hint-placeholder-count="2"><p>{{x}}</p></sc-for></div><h2>{{yg.flyH}}</h2><div class="yg-fly"><sc-for list="{{yg.fly}}" as="c" hint-placeholder-count="3"><a href="{{c.href}}"><img src="{{c.img}}" alt=""><span>{{c.name}}</span></a></sc-for></div><div class="yg-lks"><a href="#young">{{yg.again}}</a></div>\n</sc-if>\n<sc-if value="{{yg.stop}}" hint-placeholder-val="{{ false }}">\n',
         '<div class="yg-top"><div class="yg-pic">']
    for i in art.SCENES:
        o.append(f'<sc-if value="{{{{yg.is.{i}}}}}" hint-placeholder-val="{{{{ false }}}}">{art.scene(i)}</sc-if>\n')
    o.append('<sc-if value="{{yg.moves}}" hint-placeholder-val="{{ false }}"><button class="yg-pause" onClick="{{yg.play}}" aria-label="{{yg.playL}}" title="{{yg.playL}}">{{yg.playI}}</button></sc-if></div>\n'
             '<div class="yg-say"><sc-for list="{{yg.p}}" as="x" hint-placeholder-count="3"><p>{{x}}</p></sc-for><sc-if value="{{yg.canRead}}" hint-placeholder-val="{{ false }}"><button class="yg-btn" onClick="{{yg.read}}"><span aria-hidden="true">{{yg.readI}}</span>{{yg.readL}}</button></sc-if></div></div>\n'
             '<section class="yg-box"><h2>{{yg.t.tryH}}</h2><sc-if value="{{yg.hasGrown}}" hint-placeholder-val="{{ false }}"><p class="yg-grown">{{yg.grown}}</p></sc-if><div class="yg-need"><p><strong>{{yg.t.need}}</strong> {{yg.need}}</p><p>{{yg.mins}}</p></div>\n')
    for i, L in art.STEPS.items():
        D = art.steps(i)
        o.append(f'<sc-if value="{{{{yg.is.{i}}}}}" hint-placeholder-val="{{{{ false }}}}"><ol class="yg-steps">'
                 + ''.join(f'<li>{d}<div><span class="yg-no" aria-hidden="true">{k + 1}</span><span>{{{{yg.s.{k}}}}}</span></div></li>' for k, d in enumerate(D[:-1])) + '</ol></sc-if>\n')
    o.append('<sc-if value="{{yg.hasNote}}" hint-placeholder-val="{{ false }}"><p>{{yg.note}}</p></sc-if>\n<div><button class="yg-btn" onClick="{{yg.openSee}}" aria-expanded="{{yg.seenA}}">{{yg.t.did}}</button></div>\n<sc-if value="{{yg.seen}}" hint-placeholder-val="{{ false }}"><div class="yg-see" role="status">')
    for i in art.STEPS:
        o.append(f'<sc-if value="{{{{yg.is.{i}}}}}" hint-placeholder-val="{{{{ false }}}}">{art.steps(i)[-1]}</sc-if>')
    o.append('<p>{{yg.see}}</p></div></sc-if></section>\n'
             '<section style="display: flex; flex-direction: column; gap: 14px"><h2>{{yg.ask}}</h2><div class="yg-opts" role="group" aria-label="{{yg.t.askH}}"><sc-for list="{{yg.opts}}" as="o" hint-placeholder-count="3"><button onClick="{{o.pick}}" style="{{o.style}}"><span>{{o.label}}</span><span>{{o.mark}}</span></button></sc-for></div><p class="yg-ver" role="status">{{yg.verdict}}</p></section>\n'
             '<a class="yg-next" href="{{yg.nextHref}}"><span><small>{{yg.nextK}}</small>{{yg.nextQ}}</span><span aria-hidden="true">→</span></a>\n<div class="yg-lks"><a href="{{yg.moreHref}}">{{yg.more}}</a><a href="#young">{{yg.back}}</a></div>\n</sc-if>\n</div>\n</sc-if>')
    return ''.join(o)


BAND = '<a class="yg-band" href="#young"><img src="{{ygBand.img}}" alt=""><span><b>{{ygBand.h}}</b><span>{{ygBand.p}}</span></span><span class="yg-btn">{{ygBand.go}}</span></a>'


def put(s, a, b, body, before):
    """Replace what stands between the markers a and b, or write it in front of `before` the first time."""
    s = re.sub(re.escape(a) + '.*?' + re.escape(b) + '\n', '', s, flags=re.S)
    i = s.index(before)
    return s[:i] + a + body + b + '\n' + s[i:]


if __name__ == '__main__':
    s = open(P, encoding='utf-8').read()
    n = len(re.findall(r'\{ id: ', STOPS))
    assert n == len(art.SCENES) == len(art.STEPS)
    s = put(s, '<!--young-->', '<!--end young-->', template(), '<sc-if value="{{isLearnAll}}"')
    s = put(s, '<!--ygband-->', '<!--end ygband-->', BAND, '<section class="hm-sec"><div class="hm-h"><h2>{{home.acH}}</h2>')
    s = put(s, '<!--ygband2-->', '<!--end ygband2-->', BAND, '<sc-for list="{{lgroups}}"')
    s = put(s, '<style id="skyoung">', '</style>', CSS, '</helmet>')
    s = put(s, '/*young*/', '/*end young*/', '\n' + JS.replace('@N@', str(n)).replace('@STOPS@', STOPS), 'const LESSON_GROUPS = ')
    open(P, 'w', encoding='utf-8').write(s)
    print('young:', n, 'stops')
