<script setup>
// Pagina CHI SIAMO: /chi-siamo (it) e /en/about (en).
// Niente recapiti qui: stanno nella pagina Contatti e nel footer.
definePageMeta({
    i18n: { paths: { en: '/about' } },
})

const { t } = useI18n()
const localePath = useLocalePath()

// TEAM: i nomi non si traducono → stanno qui; il ruolo sta nei JSON
// (about.team.members.<id>.role)
const team = [
    { id: 'piter', name: 'Piter', img: '/images/chi-siamo/team/piter.jpg' },
    { id: 'davide', name: 'Davide', img: '/images/chi-siamo/team/davide.jpg' },
]

// Foto del carosello in alto (campi spiegati in HeroCarousel)
const slides = [
    { id: 'serpentina', alt: 'home.carousel.items.serpentina', img: '/images/home/hero/serpentina-giardino.jpg', mobile: '/images/home/hero/serpentina-telefono.jpg' },
    { id: 'tavolata', alt: 'about.carousel.tavolata', img: '/images/chi-siamo/lavori/tavolata-giardino.jpg', position: 'object-[60%_85%]' },
    { id: 'alberi', alt: 'about.carousel.alberi', img: '/images/chi-siamo/lavori/cena-alberi.jpg', position: 'object-[50%_55%]' },
    { id: 'cortileVerde', alt: 'about.carousel.cortileVerde', img: '/images/chi-siamo/lavori/cortile-verde.jpg', position: 'object-[50%_40%]' },
]

// I tre valori della missione: solo chiavi, i testi sono nei JSON
const values = ['care', 'punctuality', 'custom']

useSeoMeta({
    title: () => t('about.title'),
    description: () => t('about.intro'),
})
</script>

<template>
    <div>
        <!-- 1. INTRO: come l'hero della Home, carosello a tutta larghezza con il testo sopra -->
        <section class="relative">
            <HeroCarousel :slides="slides" />
            <!-- Sfumatura: scura in alto (testo) e in basso (pallini), più chiara al centro.
         pointer-events-none: i clic arrivano a frecce e pallini sotto -->
            <div
                class="pointer-events-none absolute inset-0 bg-linear-to-b from-inchiostro/90 via-inchiostro/30 via-60% to-inchiostro/70">
                <div class="mx-auto max-w-6xl px-4 pt-10 text-avorio md:pt-16">
                    <!-- L'unico h1 della pagina -->
                    <h1 class="text-6xl md:text-8xl">{{ $t('about.title') }}</h1>
                    <p class="mt-6 max-w-2xl text-xl md:text-2xl">{{ $t('about.intro') }}</p>
                </div>
            </div>
        </section>

        <!-- 2. MISSIONE: fascia "carta" come la presentazione della Home -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <h2 class="font-serif text-3xl text-oliva">{{ $t('about.mission.title') }}</h2>
                <p class="mt-4 max-w-3xl leading-relaxed">{{ $t('about.mission.text') }}</p>
                <ul class="mt-8 grid gap-6 md:grid-cols-3">
                    <li v-for="v in values" :key="v">
                        <h3 class="font-serif text-xl">{{ $t(`about.mission.values.${v}.title`) }}</h3>
                        <p class="mt-2 text-sm">{{ $t(`about.mission.values.${v}.text`) }}</p>
                    </li>
                </ul>
            </div>
        </section>

        <!-- 3. TEAM -->
        <section class="mx-auto max-w-6xl px-4 py-16">
            <h2 class="font-serif text-3xl text-oliva">{{ $t('about.team.title') }}</h2>
            <ul class="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                <li v-for="m in team" :key="m.id" class="overflow-hidden rounded-2xl border border-bordo bg-carta">
                    <!-- width/height = proporzione 4:5 riservata prima del caricamento
               (niente "salto" della pagina); alt = nome, perché la foto È la persona -->
                    <img :src="m.img" :alt="m.name" width="400" height="500" loading="lazy"
                        class="aspect-4/5 w-full object-cover">
                    <div class="p-5">
                        <h3 class="font-serif text-xl">{{ m.name }}</h3>
                        <p class="text-sm text-oliva">{{ $t(`about.team.members.${m.id}.role`) }}</p>
                    </div>
                </li>
            </ul>
        </section>

        <!-- 4. I NOSTRI LAVORI: stesso componente della Home, qui su fascia "carta" -->
        <section class="bg-carta py-16">
            <div class="mx-auto max-w-6xl px-4">
                <OurWorks />
            </div>
        </section>


        <!-- 5. COME LAVORIAMO: stesso componente della Home. pt-16: stacca dalla fascia "carta" sopra -->

        <HowWeWork />



        <!-- Chiusura: invito verso il catalogo, non i recapiti -->
        <section class="mx-auto max-w-4xl px-4 py-16 text-center">
            <NuxtLink :to="localePath('categorie')"
                class="py-2 inline-block rounded bg-oliva px-6 py-3 text-avorio hover:bg-oliva-chiaro">
                {{ $t('home.cta') }}
            </NuxtLink>
        </section>
    </div>
</template>