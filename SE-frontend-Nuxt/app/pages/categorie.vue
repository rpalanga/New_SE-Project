<script setup>
// Pagina PADRE di /categorie/...: fa solo da contenitore.
// La pagina figlia (index.vue → redirect, oppure [slug].vue) compare dove c'è <NuxtPage />.
// Le pillole ora sono nella figlia (componente CategoryPills), sotto il banner.

// Percorso inglese: /en/categories (l'italiano resta il nome del file: /categorie)
definePageMeta({
  i18n: { paths: { en: '/categories' } },
})
</script>

<template>
  <!-- Larghezza massima e margini comuni a tutte le pagine delle categorie -->
  <section class="mx-auto max-w-6xl px-4 py-10">
    <NuxtPage />
  </section>
</template>