<script setup>
const localePath = useLocalePath()
// Stessa chiamata (e stessa cache) della pagina Categorie
const { data: categories, status, error } = await useCategories()

// Categorie in evidenza: le prime 3.
// computed: si ricalcola da solo quando arrivano i dati.
// "?." perché data può essere undefined finché non arriva la risposta.
const featured = computed(() => categories.value?.slice(0, 3) ?? [])
</script>

<template>
  <div>
    <!-- HERO: testo a sinistra, immagine a destra (su mobile uno sotto l'altro) -->
    <section class="mx-auto grid max-w-6xl items-center gap-8 px-4 py-16 md:grid-cols-2">
      <div>
        <h1 class="text-4xl text-oliva md:text-5xl">{{ $t('home.title') }}</h1>
        <p class="mt-4 text-lg">{{ $t('home.subtitle') }}</p>
        <!-- Invito all'azione: porta alla pagina Categorie nella lingua attuale -->
        <NuxtLink
          :to="localePath('categorie')"
          class="mt-8 inline-block rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro"
        >
          {{ $t('home.cta') }}
        </NuxtLink>
      </div>
      <!-- Segnaposto dell'immagine: diventerà una foto in public/ -->
      <div class="aspect-[4/3] rounded-lg bg-sabbia" />
    </section>

    <!-- PRESENTAZIONE: chi siamo in breve + tre punti di forza -->
    <section class="bg-carta py-16">
      <div class="mx-auto max-w-6xl px-4">
        <h2 class="text-3xl text-oliva">{{ $t('home.about.title') }}</h2>
        <p class="mt-4 max-w-3xl">{{ $t('home.about.text') }}</p>
        <ul class="mt-8 grid gap-6 md:grid-cols-3">
          <!-- Le chiavi dei tre punti sono in it.json / en.json -->
          <li v-for="point in ['delivery', 'setup', 'quote']" :key="point">
            <h3 class="text-xl">{{ $t(`home.points.${point}.title`) }}</h3>
            <p class="mt-2 text-sm">{{ $t(`home.points.${point}.text`) }}</p>
          </li>
        </ul>
      </div>
    </section>

    <!-- CATEGORIE IN EVIDENZA: riusa CardCategory -->
    <section class="mx-auto max-w-6xl px-4 py-16">
      <div class="mb-8 flex items-end justify-between">
        <h2 class="text-3xl text-oliva">{{ $t('home.featured') }}</h2>
        <NuxtLink :to="localePath('categorie')" class="text-oliva-chiaro hover:underline">
          {{ $t('home.seeAll') }}
        </NuxtLink>
      </div>

      <!-- Stessi tre stati della pagina Categorie -->
      <p v-if="status === 'pending'">{{ $t('common.loading') }}</p>
      <p v-else-if="error" class="text-red-700">{{ $t('common.error') }}</p>
      <ul v-else class="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
        <li v-for="category in featured" :key="category.id">
          <CardCategory :category="category" />
        </li>
      </ul>
    </section>
  </div>
</template>