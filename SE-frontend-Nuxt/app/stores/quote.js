// Store Pinia del PREVENTIVO: la lista dei prodotti che il cliente vuole richiedere.
// Niente prezzi: solo prodotto + quantità. In Nuxt 5 diventerà items: [{ product: id, quantity }]
// per il POST /api/clients.
//
// "Setup store": stessa forma di un composable.
//   ref()      → STATE   (i dati)
//   computed() → GETTER  (valori calcolati dallo state)
//   function   → ACTION  (le operazioni che cambiano lo state)
// defineStore e la cartella stores/ si importano in automatico grazie a @pinia/nuxt.
export const useQuoteStore = defineStore('quote', () => {
  // ── STATE ─────────────────────────────────────────────
  // Ogni riga: { product: { id, code, name, name_en, img }, quantity }
  // Salvo un piccolo "snapshot" del prodotto: la pagina Preventivo
  // lo mostra senza rifare chiamate all'API.
  const items = ref([])

  // ── GETTER ────────────────────────────────────────────
  // Badge dell'header = numero di RIGHE (150 sedie + 20 tavoli = 2)
  const count = computed(() => items.value.length)
  const isEmpty = computed(() => items.value.length === 0)

  // ── ACTION ────────────────────────────────────────────
  // Funzione di supporto: cerca la riga di un prodotto (undefined se non c'è)
  function findRow(id) {
    return items.value.find((item) => item.product.id === id)
  }

  // Aggiunge un prodotto. Se c'è già, SOMMA la quantità invece di creare una seconda riga.
  // quantity = 1 è il valore di default (il "+" della card non lo passa)
  function add(product, quantity = 1) {
    const row = findRow(product.id)
    if (row) {
      row.quantity += quantity
      return
    }
    items.value.push({
      // Copio SOLO i campi che servono: non tutto l'oggetto dell'API
      product: {
        id: product.id,
        code: product.code,
        name: product.name,
        name_en: product.name_en,
        img: product.img,
      },
      quantity,
    })
  }

  // Toglie una riga. filter crea un array nuovo senza quel prodotto
  function remove(id) {
    items.value = items.value.filter((item) => item.product.id !== id)
  }

  // Cambia la quantità di una riga, con un minimo di 1
  // (per scendere a zero c'è "Rimuovi")
  function setQuantity(id, quantity) {
    const row = findRow(id)
    if (row) row.quantity = Math.max(1, quantity)
  }

  // Svuota tutto (in Nuxt 5 si userà anche dopo un invio riuscito)
  function clear() {
    items.value = []
  }

  // Con un setup store va restituito TUTTO lo state (items),
  // altrimenti Pinia non lo vede: niente SSR né devtools.
  // findRow non serve fuori, quindi non lo restituisco (resta "privato").
  return { items, count, isEmpty, add, remove, setQuantity, clear }
})