<script setup>
const localePath = useLocalePath()
// Stessa chiamata (e stessa cache) della pagina Categorie
const { data: categories, status, error } = await useCategories()

// Categorie in evidenza: le prime 3.
// computed: si ricalcola da solo quando arrivano i dati.
// "?." perché data può essere undefined finché non arriva la risposta.
const featured = computed(() => categories.value?.slice(0, 3) ?? [])
const { t } = useI18n()
// Titolo e descrizione della Home si aggiornano quando cambia la lingua
useSeoMeta({
    title: () => t('home.title'),
    description: () => t('home.subtitle'),
})
</script>

<template>
    <div>
        <!-- HERO: carosello a tutta larghezza con il testo sopra, in basso a sinistra -->
        <section class="relative">
            <HeroCarousel />

            <!-- Strato sopra le foto: sfumatura scura dal basso (bg-linear-to-t, Tailwind 4)
         perché il testo chiaro si legga su qualsiasi foto.
         pointer-events-none: i clic "passano attraverso" e arrivano a frecce e pallini sotto -->
            <div
                class="pointer-events-none absolute inset-0 flex items-end bg-linear-to-t from-inchiostro/80 via-inchiostro/30 to-transparent">
                <!-- Stessa larghezza massima del resto della pagina: il testo resta allineato al logo -->
                <div class="mx-auto w-full max-w-6xl px-4 pb-16 text-avorio">
                    <!-- Resta l'unico h1 della pagina -->
                    <h1 class="max-w-2xl text-4xl md:text-6xl">{{ $t('home.title') }}</h1>
                    <p class="mt-4 max-w-xl text-lg">{{ $t('home.subtitle') }}</p>
                    <!-- pointer-events-auto: SOLO il bottone torna cliccabile (lo strato è "trasparente" ai clic) -->
                    <NuxtLink :to="localePath('categorie')"
                        class="pointer-events-auto mt-8 inline-block rounded bg-avorio px-6 py-3 text-oliva hover:bg-sabbia">
                        {{ $t('home.cta') }}
                    </NuxtLink>
                </div>
            </div>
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