<script setup>
// Menu a pillole con tutte le categorie: evidenzia quella aperta.
// Usato in categorie/[slug].vue, sotto il banner.

// Stessa key 'categories' della Home e di index.vue: i dati sono già in cache,
// nessuna richiesta in più al backend
const { data: categories, status, error } = await useCategories()
const { localized } = useLocalized()
const localePath = useLocalePath()
// route.params.slug = la categoria aperta (es. 'sedie' o 'chairs')
const route = useRoute()
</script>

<template>
  <!-- Se l'elenco non arriva, la pagina della categoria resta comunque usabile:
       mostro solo il messaggio al posto delle pillole -->
  <p v-if="status === 'pending'">{{ $t('common.loading') }}</p>
  <p v-else-if="error" class="text-red-700">{{ $t('common.error') }}</p>

  <!-- <nav> perché è un menu di navigazione. Fascia con bordo sopra e sotto, come nel mockup -->
  <nav v-else :aria-label="$t('nav.categories')" class="mb-10 border-t border-bordo-chiaro py-4">
    <ul class="flex flex-wrap gap-2">
      <li v-for="category in categories" :key="category.id">
        <!-- class = classi comuni; :class = SOLO una delle due serie (attiva / normale), mai entrambe -->
        <NuxtLink
          :to="localePath({ name: 'categorie-slug', params: { slug: localized(category, 'slug') } })"
          class="flex min-h-11 items-center rounded-full border px-4 text-sm"
          :class="route.params.slug === localized(category, 'slug')
            ? 'border-oliva bg-oliva text-avorio'
            : 'border-bordo hover:bg-sabbia'"
        >
          {{ localized(category, 'name') }}
        </NuxtLink>
      </li>
    </ul>
  </nav>
</template>