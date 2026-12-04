// Recapiti dell'azienda dall'API Django (GET /api/contacts).
// Stesso schema di useCategories: un'unica funzione con opzioni sempre uguali,
// così ogni componente che la usa condivide la stessa chiamata e la stessa cache.
export function useContacts() {
  // Configurazione runtime: apiBase arriva da NUXT_PUBLIC_API_BASE (.env)
  const config = useRuntimeConfig()

  return useFetch('/contacts', {
    // Indirizzo base dell'API (es. http://127.0.0.1:8000/api)
    baseURL: config.public.apiBase,
    // Chiave della cache: chi usa 'contacts' riceve gli stessi dati,
    // senza una seconda richiesta
    key: 'contacts',
    // Django risponde { success, results: [...] }: teniamo solo la lista
    transform: (res) => res.results,
  })
}