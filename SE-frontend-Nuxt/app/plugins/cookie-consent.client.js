// Banner dei cookie (CookieConsent) + Tag Manager.
// Tag Manager si carica SOLO dopo che la persona ha accettato almeno una categoria.
import * as CookieConsent from 'vanilla-cookieconsent'
import 'vanilla-cookieconsent/dist/cookieconsent.css'

export default defineNuxtPlugin((nuxtApp) => {
  const { gtmId } = useRuntimeConfig().public
  // Senza ID: niente Tag Manager, quindi niente banner
  if (!gtmId) return

  // La coda in cui Tag Manager legge i comandi
  window.dataLayer = window.dataLayer || []
  function gtag() { window.dataLayer.push(arguments) }

  let gtmLoaded = false

  function applyConsent() {
    // Traduce la scelta del banner nei consensi che capisce Google
    const analytics = CookieConsent.acceptedCategory('analytics') ? 'granted' : 'denied'
    const marketing = CookieConsent.acceptedCategory('marketing') ? 'granted' : 'denied'
    const consent = {
      analytics_storage: analytics,
      ad_storage: marketing,
      ad_user_data: marketing,
      ad_personalization: marketing,
    }

    // Già caricato: la persona ha cambiato scelta, si aggiornano solo i consensi
    if (gtmLoaded) return gtag('consent', 'update', consent)
    // Tutto rifiutato: Tag Manager non parte
    if (analytics === 'denied' && marketing === 'denied') return

    // Prima i consensi, poi lo script: l'ordine conta
    gtag('consent', 'default', consent)
    gtag('js', new Date())
    const script = document.createElement('script')
    script.async = true
    script.src = `https://www.googletagmanager.com/gtm.js?id=${gtmId}`
    document.head.appendChild(script)
    gtmLoaded = true
  }

  // app:mounted = la pagina è pronta: il banner non disturba l'hydration
  nuxtApp.hook('app:mounted', () => {
    CookieConsent.run({
      // Alla prima scelta e a ogni apertura del sito
      onConsent: applyConsent,
      // Quando la scelta viene cambiata dal footer
      onChange: applyConsent,

      categories: {
        // Sempre attivi: non servono consensi
        necessary: { enabled: true, readOnly: true },
        // autoClear: se il consenso viene tolto, cancella i cookie e ricarica la pagina
        analytics: { autoClear: { cookies: [{ name: /^_ga/ }], reloadPage: true } },
        marketing: { autoClear: { cookies: [{ name: /^_fb/ }], reloadPage: true } },
      },

      language: {
        default: nuxtApp.$i18n.locale.value,
        translations: {
          it: {
            consentModal: {
              title: 'Usiamo i cookie',
              description: 'Con il tuo consenso usiamo cookie di statistica e di marketing, anche di terze parti. Se rifiuti o chiudi con la X, restano solo quelli necessari. <a href="/privacy">Informativa privacy</a>',
              acceptAllBtn: 'Accetta tutti',
              acceptNecessaryBtn: 'Rifiuta',
              showPreferencesBtn: 'Scegli',
              closeIconLabel: 'Rifiuta e chiudi',
            },
            preferencesModal: {
              title: 'Preferenze cookie',
              acceptAllBtn: 'Accetta tutti',
              acceptNecessaryBtn: 'Rifiuta',
              savePreferencesBtn: 'Salva le scelte',
              closeIconLabel: 'Chiudi',
              sections: [
                { title: 'Necessari', description: 'Ricordano la tua scelta sui cookie. Sono sempre attivi.', linkedCategory: 'necessary' },
                { title: 'Statistiche', description: 'Google Analytics: ci dice quante persone visitano il sito e quali pagine guardano.', linkedCategory: 'analytics' },
                { title: 'Marketing', description: 'Pixel di Meta: serve a misurare le inserzioni su Facebook e Instagram e a mostrarle a chi ha visitato il sito.', linkedCategory: 'marketing' },
              ],
            },
          },
          en: {
            consentModal: {
              title: 'We use cookies',
              description: 'With your consent we use analytics and marketing cookies, including third-party ones. If you reject or close with the X, only the necessary ones remain. <a href="/en/privacy">Privacy notice</a>',
              acceptAllBtn: 'Accept all',
              acceptNecessaryBtn: 'Reject',
              showPreferencesBtn: 'Choose',
              closeIconLabel: 'Reject and close',
            },
            preferencesModal: {
              title: 'Cookie preferences',
              acceptAllBtn: 'Accept all',
              acceptNecessaryBtn: 'Reject',
              savePreferencesBtn: 'Save choices',
              closeIconLabel: 'Close',
              sections: [
                { title: 'Necessary', description: 'They remember your cookie choice. Always active.', linkedCategory: 'necessary' },
                { title: 'Analytics', description: 'Google Analytics: tells us how many people visit the website and which pages they view.', linkedCategory: 'analytics' },
                { title: 'Marketing', description: 'Meta Pixel: measures our Facebook and Instagram ads and shows them to people who visited the website.', linkedCategory: 'marketing' },
              ],
            },
          },
        },
      },
    })
  })

  // Cambio lingua dal menu: cambia anche il banner
  watch(nuxtApp.$i18n.locale, (locale) => CookieConsent.setLanguage(locale))
})
