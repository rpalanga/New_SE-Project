<script setup>
// Pagina CONTATTI: in Nuxt 5 conterrà il form di richiesta (POST /api/clients)
// con il riepilogo del carrello sopra. Per ora è un segnaposto, così il bottone
// "Inoltraci la tua richiesta" porta già a una pagina vera.
// URL: /contatti (it) e /en/contact (en). Nome della rotta: 'contatti'.
definePageMeta({
  i18n: { paths: { en: '/contact' } },
})

const { t } = useI18n()

useSeoMeta({
  title: () => t('contact.title'),
})
</script>

<template>
  <section class="mx-auto max-w-4xl px-4 py-10">
    <h1 class="font-serif text-5xl text-oliva">{{ $t('contact.title') }}</h1>
    <!-- Testo provvisorio: in Nuxt 5 qui arrivano il riepilogo e il form -->
    <p class="mt-4 text-lg text-inchiostro/75">{{ $t('contact.soon') }}</p>
  </section>
</template>