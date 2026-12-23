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
    // Dominio del sito: rende ASSOLUTI canonical, hreflang e og:url (Google li vuole completi).
    // Sovrascrivibile all'avvio, senza rifare la build: NUXT_PUBLIC_I18N_BASE_URL=https://...
    baseUrl: 'https://saponarieventi.it',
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
  app: {
    head: {
      // Favicon: scheda del browser, risultati di Google (≥ 48 px), icona su iPhone.
      // I file stanno in public/, quindi si servono dalla radice: /favicon.ico
      link: [
        { rel: 'icon', href: '/favicon.ico', sizes: '48x48' },
        { rel: 'icon', type: 'image/png', href: '/favicon-96x96.png', sizes: '96x96' },
        { rel: 'apple-touch-icon', href: '/apple-touch-icon.png' },
      ],
    },
  },
  // Fissa il comportamento di Nuxt a questa data: lasciarlo com'è
  compatibilityDate: '2025-07-15',
  // Strumenti di sviluppo nel browser (icona in basso nella pagina)
  devtools: { enabled: true },
  // Tutto ciò che sta in "public" arriva anche al browser: niente segreti qui.
  // Configurazione letta all'AVVIO (non alla build): si cambia con le variabili NUXT_...
  runtimeConfig: {
    // PRIVATA: la vede solo il server Nuxt, non arriva mai al browser.
    // Da qui il server prende i dati mentre prepara la pagina (SSR), parlando
    // direttamente con Django. Sviluppo: http://127.0.0.1:8000/api, Docker: http://web:8000/api
    // Variabile: NUXT_API_BASE_SERVER (apiBaseServer in maiuscolo con "_")
    apiBaseServer: '',
    public: {
      // Per il BROWSER: '/api' sullo stesso dominio del sito, senza barra finale.
      // In produzione lo smista Caddy, in sviluppo il devProxy qui sotto.
      apiBase: '/api',
      // ID di Tag Manager. Vuoto = Tag Manager spento.
      // Variabile: NUXT_PUBLIC_GTM_ID
      gtmId: '',
    },
  },

  // Solo con "npm run dev": manda /api e /storage a Django, come fa Caddy in produzione.
  // Il proxy toglie il prefisso dalla richiesta e lo attacca al target: per questo il target lo ripete.
  // changeOrigin: Django riceve Host 127.0.0.1:8000, che sta in ALLOWED_HOSTS.
  nitro: {
    devProxy: {
      '/api': { target: 'http://127.0.0.1:8000/api', changeOrigin: true },
      '/storage': { target: 'http://127.0.0.1:8000/storage', changeOrigin: true },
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