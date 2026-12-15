// Votos del grupo del crucero: cada uno elige su nombre (por confianza) y vota cada excursión.
// La misma tabla guarda quién se apunta (VA:, valor 1) y las compras del grupo (CO:, 1 me encargo, 2 comprado).
const CORS = { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type' };
const json = (datos, status = 200) => Response.json(datos, { status, headers: CORS });
const MAX = 6;                       // somos seis
const ITEM = /^([A-Z]{2}:)?[A-Z0-9]{3,10}$/; // excursión (GER01), apuntarse (VA:GER01) o compra del grupo (CO:FLAMTREN)
const UUID = /^[0-9a-f-]{36}$/;

async function estado(env) {
  const [p, v] = await env.DB.batch([
    env.DB.prepare('SELECT id, nombre FROM personas ORDER BY creado'),
    env.DB.prepare('SELECT persona, item, valor FROM votos WHERE valor <> 0'),
  ]);
  return json({ personas: p.results, votos: v.results.map(r => [r.persona, r.item, r.valor]) });
}

async function persona(d, env) {
  const nombre = typeof d.nombre === 'string' ? d.nombre.trim().replace(/\s+/g, ' ').slice(0, 24) : '';
  if (!nombre) return json({ error: 'Falta el nombre' }, 400);
  const ya = await env.DB.prepare('SELECT id, nombre FROM personas WHERE lower(nombre) = lower(?1)').bind(nombre).first();
  if (ya) return json(ya);
  const { n } = await env.DB.prepare('SELECT count(*) AS n FROM personas').first();
  if (n >= MAX) return json({ error: `Ya estáis los ${MAX}` }, 409);
  const id = crypto.randomUUID();
  await env.DB.prepare('INSERT INTO personas (id, nombre, creado) VALUES (?1, ?2, ?3)').bind(id, nombre, new Date().toISOString()).run();
  return json({ id, nombre });
}

async function voto(d, env) {
  if (!UUID.test(d.persona) || !ITEM.test(d.item) || ![-1, 0, 1, 2].includes(d.valor)) return json({ error: 'Voto no válido' }, 400);
  const r = await env.DB.prepare(
    `INSERT INTO votos (persona, item, valor) SELECT ?1, ?2, ?3 WHERE EXISTS (SELECT 1 FROM personas WHERE id = ?1)
     ON CONFLICT(persona, item) DO UPDATE SET valor = ?3`
  ).bind(d.persona, d.item, d.valor).run();
  return r.meta.changes ? json({ ok: true }) : json({ error: 'No te conozco' }, 404);
}

export default {
  async fetch(request, env) {
    if (request.method === 'OPTIONS') return new Response(null, { headers: CORS });
    const { pathname } = new URL(request.url);
    try {
      if (request.method === 'GET' && pathname === '/estado') return await estado(env);
      if (request.method === 'POST' && (pathname === '/persona' || pathname === '/voto')) {
        if (Number(request.headers.get('content-length') || 0) > 2000) return json({ error: 'Demasiado grande' }, 413);
        const d = await request.json().catch(() => ({}));
        return await (pathname === '/persona' ? persona(d, env) : voto(d, env));
      }
      return json({ error: 'No existe' }, 404);
    } catch (e) {
      return json({ error: 'Error del servidor' }, 500);
    }
  },
};
