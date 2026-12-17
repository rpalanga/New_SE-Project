// Composable: elenco delle categorie dall'API Django.
// UN solo posto per questa chiamata: la usano la Home e la pagina Categorie.
// Stessa key + stesse opzioni → Nuxt condivide i dati (una sola richiesta)
// e non mostra il warning "options must be consistent".
//
// Uso:  const { data: categories, status, error } = await useCategories()
export function useCategories() {
  return useFetch('/categories', {
    // Server → Django diretto, browser → /api (vedi useApiBase.js)
    baseURL: useApiBase(),
    // Chiave della cache condivisa tra le pagine. Serve anche perché server e browser
    // usano un baseURL diverso: con la key fissa il browser riusa i dati del server.
    key: 'categories',
    // Django risponde { success, results: [...] }: tengo solo l'array
    transform: (res) => res.results,
  })
}