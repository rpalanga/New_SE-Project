<script setup>
// Prop ricevuta dal genitore (<CardCategory :category="category" />):
// un oggetto categoria dell'API { id, name, name_en, slug, slug_en, img, code, ... }
const props = defineProps({
  category: { type: Object, required: true },
})
const { localized } = useLocalized()
// localePath aggiunge /en e traduce "categorie" → "categories" (vedi categorie/[slug].vue)
const localePath = useLocalePath()
</script>

<template>
  <!-- Tutta la card è un link: si clicca ovunque (immagine o nome).
       group = permette ai figli di reagire all'hover del link (group-hover:...) -->
  <NuxtLink
    :to="localePath({ name: 'categorie-slug', params: { slug: localized(props.category, 'slug') } })"
    class="group block overflow-hidden rounded-lg border border-bordo bg-carta hover:border-oliva-chiaro"
  >
    <article>
      <!-- img può essere null (ImageField null=True): niente <img> rotta.
           alt="": il nome è già scritto sotto, lo screen reader non lo legge due volte -->
      <img
        v-if="props.category.img"
        :src="props.category.img"
        alt=""
        class="aspect-4/3 w-full object-cover"
        loading="lazy"
      >
      <!-- Segnaposto color sabbia quando manca l'immagine -->
      <div v-else class="aspect-4/3 w-full bg-sabbia" />

      <!-- group-hover:underline = sottolineo il nome quando il mouse è su QUALSIASI punto della card -->
      <h3 class="p-4 font-serif text-xl text-oliva group-hover:underline">
        {{ localized(props.category, 'name') }}
      </h3>
    </article>
  </NuxtLink>
</template>