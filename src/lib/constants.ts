export const SITE_ORIGIN = import.meta.env?.SITE_ORIGIN ?? 'https://memet1968konya.github.io/d-nyatv'
export const DATA_DIR = import.meta.env?.DATA_DIR ?? './temp/data'
export const STATIC_DIR = import.meta.env?.STATIC_DIR ?? './static'
export const DEFAULT_QUERY = import.meta.env?.DEFAULT_QUERY ?? 'is_closed:false'

export const SITE_BASE = new URL(SITE_ORIGIN).pathname.replace(/\/$/, '')
