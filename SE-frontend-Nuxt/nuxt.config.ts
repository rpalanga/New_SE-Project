// https://nuxt.com/docs/api/configuration/nuxt-config
// Plugin ufficiale di Tailwind 4 per Vite (Nuxt 4 usa Vite come bundler)
import tailwindcss from '@tailwindcss/vite'

export default defineNuxtConfig({
  // Fissa il comportamento di Nuxt a questa data: lasciarlo com'è
  compatibilityDate: '2025-07-15',
  // Strumenti di sviluppo nel browser (icona in basso nella pagina)
  devtools: { enabled: true },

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