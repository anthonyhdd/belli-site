// Le code de reprise du bilan : les 4 premières réponses en 4 caractères, à taper dans l'app, sans serveur.
// Même calcul que l'app (src/belli/logic/webCode.ts, expliqué là-bas) : changer les deux ensemble.
const ABC = '0123456789ABCDEFGHJKMNPQRSTVWXYZ';
const DX = ['dx_coeliac', 'dx_wheat', 'dx_lactose', 'dx_milk'];
const TRIGGER = ['bread_pasta', 'beer', 'milk_icecream', 'cheese_yogurt'];
const TIMING = ['minutes', 'hours', 'next_day', 'no_pattern'];
const GUT = ['bloating', 'diarrhea', 'cramps', 'gas', 'nausea'];
const bits = (ids: string[], picked: string[] = []) => ids.reduce((n, id, i) => (picked.includes(id) ? n | (1 << i) : n), 0);

export function webCode(a: Record<string, string[]>): string {
  const n = (bits(DX, a.diagnosed) << 11) | (bits(TRIGGER, a.trigger) << 7) | (Math.max(0, TIMING.indexOf(a.timing?.[0] ?? '')) << 5) | bits(GUT, a.gut);
  const [x, y, z] = [n >> 10, (n >> 5) & 31, n & 31];
  return [x, y, z, (x * 3 + y * 5 + z * 7 + 11) % 32].map((v) => ABC[v]).join('');
}
