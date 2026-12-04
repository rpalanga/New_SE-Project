// https://nuxt.com/docs/api/configuration/nuxt-config
// Plugin ufficiale di Tailwind 4 per Vite (Nuxt 4 usa Vite come bundler)
import tailwindcss from '@tailwindcss/vite'

export default defineNuxtConfig({
  modules: ['@nuxtjs/i18n', '@pinia/nuxt'],
  // Configurazione delle lingue (@nuxtjs/i18n)
  i18n: {
    // Italiano su "/", inglese su "/en/..."
    strategy: 'prefix_except_default',
    defaultLocale: 'it',
    locales: [
      // code = prefisso nell'URL, language = codice per hreflang/SEO,
      // name = testo del selettore, file = traduzioni in i18n/locales/
      { code: 'it', language: 'it-IT', name: 'Italiano', file: 'it.json' },
      { code: 'en', language: 'en-US', name: 'English', file: 'en.json' },
    ],
    // Niente redirect automatico in base alla lingua del browser:
    // chi apre "/" vede sempre l'italiano e cambia lingua con il selettore
    detectBrowserLanguage: false,
  },
  // Fissa il comportamento di Nuxt a questa data: lasciarlo com'è
  compatibilityDate: '2025-07-15',
  // Strumenti di sviluppo nel browser (icona in basso nella pagina)
  devtools: { enabled: true },
  // Configurazione letta all'AVVIO (non alla build).
  // Tutto ciò che sta in "public" arriva anche al browser: niente segreti qui.
  runtimeConfig: {
    public: {
      // Indirizzo base dell'API Django, SENZA barra finale.
      // Valore vuoto di default: lo sovrascrive NUXT_PUBLIC_API_BASE nel .env
      // (regola del nome: NUXT_ + PUBLIC_ + API_BASE, cioè apiBase in maiuscolo con "_")
      apiBase: '',
    },
  },

  // CSS globale caricato in TUTTE le pagine.
  // "~" in Nuxt 4 = cartella app/  →  app/assets/css/main.css
  css: ['~/assets/css/main.css'],

  // Configurazione di Vite: qui si aggiungono i suoi plugin
  vite: {
    plugins: [
      tailwindcss(),
    ],
  },
})