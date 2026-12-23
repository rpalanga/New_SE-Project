<script setup>
const { gtmId } = useRuntimeConfig().public

// Senza ID non si carica niente
if (gtmId) {
  useHead({
    script: [
      {
        // La coda in cui Tag Manager legge gli eventi
        innerHTML: `window.dataLayer = window.dataLayer || [];
function gtag(){dataLayer.push(arguments);}
gtag('js', new Date());`,
      },
      // Lo script che ti ha mandato chi segue i social
      { src: `https://www.googletagmanager.com/gtm.js?id=${gtmId}`, async: true },
    ],
  })
}
</script>
<template>
  <div>
    <!-- Annuncia il cambio pagina ai lettori di schermo (accessibilità): si tiene -->
    <NuxtRouteAnnouncer />
    <NuxtLayout>
      <!-- Mostra la pagina della rotta corrente (come <RouterView /> in Vue) -->
      <NuxtPage />
    </NuxtLayout>
  </div>
</template>
