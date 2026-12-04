// Composable: elenco delle categorie dall'API Django.
// UN solo posto per questa chiamata: la usano la Home e la pagina Categorie.
// Stessa key + stesse opzioni → Nuxt condivide i dati (una sola richiesta)
// e non mostra il warning "options must be consistent".
//
// Uso:  const { data: categories, status, error } = await useCategories()
export function useCategories() {
  const config = useRuntimeConfig()
  // Restituisco direttamente il risultato di useFetch: chi lo chiama può fare await
  return useFetch('/categories', {
    // URL finale = baseURL + '/categories' (nessuna barra finale: Django non la vuole)
    baseURL: config.public.apiBase,
    // Chiave della cache condivisa tra le pagine
    key: 'categories',
    // Django risponde { success, results: [...] }: tengo solo l'array
    transform: (res) => res.results,
  })
}