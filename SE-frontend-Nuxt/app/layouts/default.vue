<script setup>
// useLocaleHead() calcola, per la lingua attuale:
// - lang="it-IT" / "en-US" sull'<html> (oggi è vuoto)
// - i <link rel="alternate" hreflang="..."> verso l'altra lingua (SEO)
// - i meta og:locale
// useHead() li inserisce nell'<head>. Messo nel layout vale per TUTTE le pagine.
useHead(useLocaleHead())
// Aggiunge il nome dell'azienda a ogni titolo: "Sedie Saponari Eventi."
// se una pagina non ha titolo resta solo il nome.
useHead({ titleTemplate: (title) => (title ? `${title} | Saponari Eventi` : 'Saponari Eventi') })
</script>

<template>
  <!-- min-h-screen + flex col: il footer resta in fondo anche se la pagina è corta -->
  <div class="flex min-h-screen flex-col">
    <AppHeader />
    <!-- flex-1: il main occupa tutto lo spazio libero tra header e footer -->
    <main class="flex-1">
      <!-- Qui entra la pagina (<NuxtPage /> di app.vue) -->
      <slot />
    </main>
    <AppFooter />
    <!-- Bottone flottante del preventivo: nel layout = presente su tutte le pagine -->
    <QuoteFab />
  </div>
</template>