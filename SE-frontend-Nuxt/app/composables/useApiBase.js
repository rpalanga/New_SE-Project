// Indirizzo dell'API Django, diverso a seconda di CHI fa la richiesta:
// - il server Nuxt mentre prepara la pagina (SSR): va dritto a Django
//   → runtimeConfig.apiBaseServer (Docker: http://web:8000/api)
// - il browser del visitatore: '/api' sullo stesso dominio del sito
//   → runtimeConfig.public.apiBase (Caddy in produzione, devProxy in sviluppo)
// import.meta.server è true solo quando il codice gira sul server.
export function useApiBase() {
  const config = useRuntimeConfig()
  return import.meta.server ? config.apiBaseServer : config.public.apiBase
}