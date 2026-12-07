<script setup>
// /categorie (e /en/categories) non ha un contenuto suo: porta alla prima categoria.
definePageMeta({
  i18n: { paths: { en: '/categories' } },
})

const { data: categories } = await useCategories()
const { localized } = useLocalized()
const localePath = useLocalePath()

// ?.[0]: se l'API non ha risposto (o non ci sono categorie), first = undefined
const first = categories.value?.[0]
if (first) {
  // await: obbligatorio con navigateTo (vedi documentazione).
  // In SSR diventa un vero redirect HTTP 302 ("temporaneo": la prima categoria può cambiare).
  await navigateTo(
    localePath({ name: 'categorie-slug', params: { slug: localized(first, 'slug') } }),
    { redirectCode: 302 },
  )
}
</script>

<template>
  <!-- Si vede solo se non c'è nessuna categoria da cui partire -->
  <p>{{ $t('common.error') }}</p>
</template>