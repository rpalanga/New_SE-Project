<script setup>
const localePath = useLocalePath()
const { t } = useI18n()
// Stessa chiamata (e stessa cache) della pagina Categorie
const { data: categories, status, error } = await useCategories()

// Categorie in evidenza scelte per CODICE, non per posizione:
// il codice non cambia se un giorno cambiano gli slug o l'ordine nel database.
const FEATURED_CODES = ['TC', 'SE', 'ES']

// map sui CODICI (non filter sulle categorie): l'ordine è quello della lista qui sopra
// (Tavoli curvi, Sedie, Esterni) e non quello dell'API (Sedie, Tavoli, Tavoli curvi…).
// filter(Boolean) toglie gli undefined: se un codice sparisce dal database, sparisce la card, senza errori.
const featured = computed(() =>
    FEATURED_CODES
        .map((code) => categories.value?.find((category) => category.code === code))
        .filter(Boolean),
)

// computed: i testi si ricalcolano quando cambia la lingua
const points = computed(() =>
    ['analysis', 'details', 'timing'].map((id) => ({
        title: t(`home.points.${id}.title`),
        text: t(`home.points.${id}.text`),
    })),
)
// Foto del carosello in alto (campi spiegati in HeroCarousel)
const slides = [
    { id: 'cortileArancio', alt: 'home.carousel.items.cortileArancio', img: '/images/home/hero/cortile-arancio.jpg' },
    { id: 'spirale', alt: 'home.carousel.items.spirale', img: '/images/home/hero/spirale-notte.jpg', mobile: '/images/home/hero/spirale-telefono.jpg' },
    { id: 'cerchio', alt: 'home.carousel.items.cerchio', img: '/images/home/hero/cerchio-alto.jpg', position: 'object-right md:object-center' },
    { id: 'ulivi', alt: 'home.carousel.items.ulivi', img: '/images/home/hero/ulivi-computer.jpg', mobile: '/images/home/hero/ulivi-telefono.jpg' },
    // sul computer tengo la parte bassa, dove ci sono i tavoli
    { id: 'luminarie', alt: 'home.carousel.items.luminarie', img: '/images/home/hero/luminarie.jpg', position: 'md:object-bottom' },
    { id: 'grotta', alt: 'home.carousel.items.grotta', img: '/images/home/hero/grotta-computer.jpg', mobile: '/images/home/hero/grotta-telefono.jpg' },
    { id: 'serpentina', alt: 'home.carousel.items.serpentina', img: '/images/home/hero/serpentina-giardino.jpg', mobile: '/images/home/hero/serpentina-telefono.jpg' },
]
// Title e description per Google, diversi dai testi visibili
useSeoMeta({
    title: () => t('home.seo.title'),
    description: () => t('home.seo.description'),
})
</script>

<template>
    <div>
        <!-- HERO: carosello a tutta larghezza con il testo sopra, in basso a sinistra -->
        <section class="relative">
            <HeroCarousel :slides="slides" />

            <!-- Strato sopra le foto: sfumatura scura dal basso (bg-linear-to-t, Tailwind 4)
         perché il testo chiaro si legga su qualsiasi foto.
         pointer-events-none: i clic "passano attraverso" e arrivano a frecce e pallini sotto -->
            <div
                class="pointer-events-none absolute inset-0 flex items-end bg-linear-to-t from-inchiostro/80 via-inchiostro/30 to-transparent">
                <!-- Stessa larghezza massima del resto della pagina: il testo resta allineato al logo -->
                <div class="mx-auto w-full max-w-6xl px-4 pb-16 text-avorio">
                    <!-- Resta l'unico h1 della pagina: slogan grande + riga piccola con la parola chiave -->
                    <h1 class="max-w-2xl">
                        <span class="block text-balance text-4xl md:text-6xl">{{ $t('home.hero.title') }}</span>{{ ' '
                        }}
                        <!-- font-sans: l'h1 prende il serif dal CSS di base, questa riga torna al sans -->
                        <span class="mt-4 block font-sans text-xs font-semibold uppercase tracking-widest md:text-sm">
                            {{ $t('home.hero.tagline') }}
                        </span>
                    </h1>
                    <p class="mt-4 max-w-xl text-lg">{{ $t('home.hero.subtitle') }}</p>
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
                <NumberedPoints :label="$t('home.intro.label')" :title="$t('home.intro.title')"
                    :text="$t('home.intro.text')" :points="points">
                    <!-- Finisce nello <slot /> del componente -->
                    <NuxtLink :to="localePath('chi-siamo')"
                        class="mt-12 inline-flex items-center gap-1 border-b border-inchiostro pb-0.5 text-sm hover:text-oliva">
                        {{ $t('home.intro.more') }} <span aria-hidden="true">→</span>
                    </NuxtLink>
                </NumberedPoints>
            </div>
        </section>


        <!-- I NOSTRI LAVORI: stesso componente di Chi siamo -->
        <section class="mx-auto max-w-6xl px-4 py-16">
            <OurWorks />
        </section>


        <!-- COME LAVORIAMO: il progetto in AutoCAD. Niente padding: lo danno le sezioni sopra e sotto -->

        <HowWeWork />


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