// Timing: everything on screen is placed on the narration's clock.
export const T = { dur: 0, lines: [], words: [] };
const norm = (w) => String(w).toLowerCase().replace(/[^a-z0-9']+/g, '');

export async function loadTiming() {
  const get = async (f) => {
    const r = await fetch(f, { cache: 'no-store' });
    if (!r.ok) throw new Error(`missing ${f}: run voice generator first`);
    return r.json();
  };
  const lines = await get('data/lines.json'), words = await get('data/words.json');
  T.lines = lines.lines;
  T.words = words;
  T.dur = lines.duration;
  return T;
}

export const L = (i) => {
  const l = T.lines[i];
  if (!l) throw new Error(`no line ${i}`);
  return l.start;
};

export const Le = (i) => {
  const l = T.lines[i];
  if (!l) throw new Error(`no line ${i}`);
  return l.end;
};

export const lineWords = (i) => T.words.filter((w) => w.line === i);

