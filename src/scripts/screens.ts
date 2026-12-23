/**
 * Anime les écrans recréés dans les téléphones (Phone.astro avec play="cycle" | "loop").
 * Chaque [data-at] reçoit .in à son heure (ms) ; [data-out] reçoit .out. Un écran sort
 * entièrement (opacity 0) avant que le suivant entre : rien ne se superpose.
 * L'animation ne tourne que quand le téléphone est à l'écran et l'onglet visible.
 */
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));
const visible = new WeakMap<Element, boolean>();

const io = new IntersectionObserver(
  (entries) => entries.forEach((e) => visible.set(e.target, e.isIntersecting)),
  { threshold: 0.25 },
);

async function whenVisible(phone: HTMLElement) {
  while (!visible.get(phone) || document.hidden) await sleep(250);
}

function reset(scr: HTMLElement) {
  scr.classList.add('noanim');
  scr.querySelectorAll('.in, .out').forEach((el) => el.classList.remove('in', 'out'));
  void scr.offsetWidth;
  scr.classList.remove('noanim');
}

function emit(phone: HTMLElement, idx: number, phase: 'in' | 'out') {
  phone.dispatchEvent(new CustomEvent('screen', { detail: { idx, phase } }));
}

async function run(phone: HTMLElement) {
  const screens = [...phone.querySelectorAll<HTMLElement>(':scope .screens > .scr')];
  if (!screens.length) return;
  if (reduce) {
    screens[0].classList.add('live');
    screens[0].querySelectorAll('[data-at]').forEach((el) => el.classList.add('in'));
    screens[0].querySelectorAll('[data-out]').forEach((el) => el.classList.add('out'));
    emit(phone, 0, 'in');
    return;
  }
  const hold = Number(phone.dataset.hold) || (screens.length > 1 ? 2600 : 3800);
  let i = 0;
  for (;;) {
    await whenVisible(phone);
    const scr = screens[i];
    reset(scr);
    const items = [...scr.querySelectorAll<HTMLElement>('[data-at]')].map((el) => ({
      el,
      at: Number(el.dataset.at),
      out: el.dataset.out ? Number(el.dataset.out) : null,
    }));
    scr.classList.add('live');
    emit(phone, i, 'in');
    for (const { el, at, out } of items) {
      setTimeout(() => el.classList.add('in'), at);
      if (out !== null) setTimeout(() => el.classList.add('out'), out);
    }
    const end = Math.max(0, ...items.map((x) => Math.max(x.at, x.out ?? 0)));
    await sleep(end + 600 + hold);
    emit(phone, i, 'out');
    scr.classList.add('leaving');
    await sleep(420);
    scr.classList.remove('live', 'leaving');
    i = (i + 1) % screens.length;
    await sleep(120);
  }
}

document.querySelectorAll<HTMLElement>('.phone[data-play]').forEach((phone) => {
  io.observe(phone);
  run(phone);
});

// Vidéos de l'app : lecture seulement à l'écran ; image fixe si l'utilisateur réduit les animations.
if (!reduce) {
  const vio = new IntersectionObserver(
    (entries) =>
      entries.forEach((e) => {
        const v = e.target as HTMLVideoElement;
        if (e.isIntersecting) v.play().catch(() => {});
        else v.pause();
      }),
    { threshold: 0.25 },
  );
  document.querySelectorAll<HTMLVideoElement>('video[data-autoplay]').forEach((v) => vio.observe(v));
}

// Captures animées : les infos arrivent quand le téléphone est à l'écran, et rejouent s'il revient.
if (!reduce) {
  const minuteries = new WeakMap<Element, ReturnType<typeof setTimeout>>();
  const sio = new IntersectionObserver(
    (entries) =>
      entries.forEach((e) => {
        const s = e.target.querySelector<HTMLElement>('[data-scene]')!;
        if (e.intersectionRatio >= 0.35 && !s.classList.contains('joue')) {
          s.classList.add('joue');
          minuteries.set(s, setTimeout(() => s.classList.add('fini'), (Number(s.dataset.scene) + 0.6) * 1000));
        } else if (!e.isIntersecting) {
          clearTimeout(minuteries.get(s));
          s.classList.remove('joue', 'fini');
        }
      }),
    { threshold: [0, 0.35] },
  );
  document.querySelectorAll('.phone:has([data-scene])').forEach((p) => sio.observe(p));
}
