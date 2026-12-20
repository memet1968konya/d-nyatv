const source = 'https://raw.githubusercontent.com/memet1968konya/d-nyatv/main/playlists/dunya.m3u'

export default {
  async fetch(request) {
    const path = new URL(request.url).pathname
    if (!['/dunya.m3u', '/dunya-tv.m3u', '/'].includes(path)) {
      return new Response('Bulunamadı', { status: 404 })
    }
    if (!['GET', 'HEAD'].includes(request.method)) {
      return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } })
    }
    try {
      const result = await fetch(source, { method: request.method, cf: { cacheEverything: true, cacheTtlByStatus: { '200': 300, '400-599': 0 } } })
      if (result.status !== 200 || /text\/html/i.test(result.headers.get('content-type') || '')) throw new Error()
      return new Response(result.body, { headers: {
        'Content-Type': 'audio/x-mpegurl; charset=utf-8',
        'Content-Disposition': 'inline; filename="dunya.m3u"',
        'Access-Control-Allow-Origin': '*',
        'Cache-Control': 'public, max-age=300'
      } })
    } catch {
      return new Response('Liste şu anda alınamadı', { status: 502, headers: { 'Cache-Control': 'no-store' } })
    }
  }
}
