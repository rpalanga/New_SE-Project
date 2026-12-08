// Salva il preventivo nel localStorage del browser, così non si perde ricaricando la pagina.
// ".client" nel nome = Nuxt esegue questo plugin SOLO nel browser:
// sul server localStorage non esiste (darebbe "localStorage is not defined").
export default defineNuxtPlugin(() => {
  const quote = useQuoteStore()
  // Nome della "casella" nel localStorage (si vede in DevTools → Application → Local Storage)
  const STORAGE_KEY = 'saponari-quote'

  // 1) LETTURA all'avvio: se c'è un preventivo salvato, lo rimetto nello store.
  // try/catch: il contenuto potrebbe essere rovinato (JSON non valido),
  // oppure il browser potrebbe bloccare il localStorage (navigazione privata, permessi).
  try {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      const parsed = JSON.parse(saved)
      // Accetto solo un array: qualsiasi altra cosa la ignoro
      if (Array.isArray(parsed)) quote.items = parsed
    }
  } catch {
    // Dato illeggibile: si riparte con un preventivo vuoto, senza bloccare il sito
  }

  // 2) SCRITTURA a ogni modifica.
  // deep: true → il watch scatta anche quando cambia una proprietà DENTRO l'array
  // (row.quantity += 1), non solo quando l'array viene sostituito (remove, clear).
  watch(
    () => quote.items,
    (items) => {
      try {
        // localStorage salva solo stringhe → JSON.stringify
        localStorage.setItem(STORAGE_KEY, JSON.stringify(items))
      } catch {
        // Spazio pieno o storage bloccato: il preventivo resta valido finché la pagina è aperta
      }
    },
    { deep: true },
  )
})